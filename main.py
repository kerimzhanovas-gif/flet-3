import flet as ft
import sqlite3

db = sqlite3.connect("staff.db", check_same_thread=False)
cur = db.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fio TEXT,
        job TEXT,
        money REAL
    )
""")
db.commit()

def main(page: ft.Page):
    page.title = "Система учета кадров"
    page.window_width = 750
    page.window_height = 800
    page.padding = 20
    
    input_name = ft.TextField(label="ФИО", expand=True)
    input_job = ft.TextField(label="Должность", expand=True)
    input_salary = ft.TextField(label="Зарплата", width=120)
    
    search_box = ft.TextField(label="Поиск...", prefix_icon=ft.Icons.SEARCH, expand=True)
    sort_type = ft.Dropdown(
        label="Сортировать",
        width=150,
        value="fio",
        options=[
            ft.dropdown.Option("fio", "По имени"),
            ft.dropdown.Option("money", "По зарплате"),
            ft.dropdown.Option("job", "По должности"),
        ]
    )

    table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ФИО")),
            ft.DataColumn(ft.Text("Должность")),
            ft.DataColumn(ft.Text("Оклад")),
            ft.DataColumn(ft.Text("")),
        ],
        rows=[]
    )

    def refresh_data(e=None):
        table.rows.clear()
        val = f"%{search_box.value}%"
        sort = sort_type.value
        
        cur.execute(f"SELECT * FROM users WHERE fio LIKE ? OR job LIKE ? ORDER BY {sort}", (val, val))
        res = cur.fetchall()
        
        for item in res:
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item[1])),
                        ft.DataCell(ft.Text(item[2])),
                        ft.DataCell(ft.Text(f"{item[3]} руб.")),
                        ft.DataCell(
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE, 
                                icon_color="red", 
                                on_click=lambda _, idx=item[0]: delete_user(idx)
                            )
                        ),
                    ]
                )
            )
        page.update()

    def add_user(e):
        if input_name.value and input_job.value:
            try:
                salary = float(input_salary.value)
                cur.execute("INSERT INTO users (fio, job, money) VALUES (?, ?, ?)", 
                           (input_name.value, input_job.value, salary))
                db.commit()
                input_name.value = ""
                input_job.value = ""
                input_salary.value = ""
                refresh_data()
            except ValueError:
                pass

    def delete_user(idx):
        cur.execute("DELETE FROM users WHERE id = ?", (idx,))
        db.commit()
        refresh_data()

    search_box.on_change = refresh_data
    sort_type.on_change = refresh_data

    page.add(
        ft.Text("Новый сотрудник", size=20, weight="bold"),
        ft.Row([input_name, input_job, input_salary]),
        ft.ElevatedButton("Добавить", icon=ft.Icons.ADD, on_click=add_user),
        ft.Divider(height=40),
        ft.Row([search_box, sort_type]),
        ft.Column([table], scroll=ft.ScrollMode.ALWAYS, expand=True)
    )

    refresh_data()

if __name__ == "__main__":
    ft.app(target=main)