# -*- coding: utf-8 -*-
"""Generate all 10 UML/IDEF0 diagrams for ToolDrive coursework via kroki.io"""
import base64, zlib, urllib.request, pathlib, sys, time

OUT = pathlib.Path(__file__).parent
TIMEOUT = 45

def render(code: str, engine: str, filename: str):
    compressed = zlib.compress(code.encode("utf-8"), 9)
    encoded = base64.urlsafe_b64encode(compressed).decode("ascii")
    url = f"https://kroki.io/{engine}/png/{encoded}"
    out = OUT / filename
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            out.write_bytes(resp.read())
        print(f"  OK: {filename} ({out.stat().st_size // 1024} KB)")
    except Exception as e:
        print(f"  FAIL: {filename} - {e}")

# ============================================================
# 1. USE CASE DIAGRAM
# ============================================================
def gen_use_case():
    print("[1/10] Use Case...")
    render(r"""
@startuml
left to right direction
skinparam actorStyle awesome
skinparam packageStyle rectangle
skinparam shadowing false
skinparam backgroundColor white
skinparam defaultFontName "Segoe UI"

actor "Администратор" as Admin #FFD700
actor "Менеджер" as Manager #87CEEB
actor "Оператор" as Operator #90EE90

rectangle "ToolDrive - Система управления арендой" {
    usecase "Авторизация" as UC_Auth
    usecase "Регистрация" as UC_Reg
    usecase "Смена пароля" as UC_Pass

    usecase "Просмотр техники" as UC_ViewEq
    usecase "Добавить/редактировать\nтехнику" as UC_EditEq
    usecase "Удалить технику" as UC_DelEq

    usecase "Просмотр клиентов" as UC_ViewCl
    usecase "Добавить/редактировать\nклиента" as UC_EditCl
    usecase "Удалить клиента" as UC_DelCl

    usecase "Создать аренду" as UC_Rent
    usecase "Завершить/отменить\nаренду" as UC_EndRent
    usecase "Расчёт стоимости" as UC_Calc

    usecase "Просмотр отчётов" as UC_Report
    usecase "Управление\nпользователями" as UC_Users
}

Admin --> UC_Auth
Admin --> UC_ViewEq
Admin --> UC_EditEq
Admin --> UC_DelEq
Admin --> UC_ViewCl
Admin --> UC_EditCl
Admin --> UC_DelCl
Admin --> UC_Rent
Admin --> UC_EndRent
Admin --> UC_Report
Admin --> UC_Users
Admin --> UC_Pass

Manager --> UC_Auth
Manager --> UC_ViewEq
Manager --> UC_EditEq
Manager --> UC_ViewCl
Manager --> UC_EditCl
Manager --> UC_Rent
Manager --> UC_EndRent
Manager --> UC_Report
Manager --> UC_Pass

Operator --> UC_Auth
Operator --> UC_Reg
Operator --> UC_ViewEq
Operator --> UC_ViewCl
Operator --> UC_Rent
Operator --> UC_Pass

UC_Rent ..> UC_Calc : <<include>>
UC_Auth ..> UC_Reg : <<extend>>
@enduml
""", "plantuml", "use_case.png")

# ============================================================
# 2. SEQUENCE 1 - Authentication
# ============================================================
def gen_seq1():
    print("[2/10] Sequence 1 (Auth)...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam sequenceMessageAlign center
skinparam defaultFontName "Segoe UI"

actor "Пользователь" as U
participant "LoginWindow" as LW
participant "LoginViewModel" as LVM
database "PostgreSQL" as DB

U -> LW : Ввод логина и пароля
activate LW
LW -> LVM : ExecuteLoginAsync()
activate LVM

LVM -> DB : SELECT * FROM users\nWHERE login = ?
activate DB
DB --> LVM : User (с PasswordHash)
deactivate DB

alt Пользователь не найден
    LVM --> LW : "Пользователь не найден"
    LW --> U : Отображение ошибки
else Аккаунт заблокирован
    LVM --> LW : "Аккаунт заблокирован"
    LW --> U : Отображение ошибки
else Неверный пароль
    LVM -> LVM : BCrypt.Verify(password, hash)
    LVM --> LW : "Неверный пароль"
    LW --> U : Отображение ошибки
else Успешная авторизация
    LVM -> LVM : BCrypt.Verify(password, hash) = true
    LVM -> DB : UPDATE users\nSET last_login_at = NOW()
    activate DB
    DB --> LVM : OK
    deactivate DB
    LVM -> LVM : AppSession.Login(user, role)
    LVM --> LW : OnLoginSuccess
    deactivate LVM
    LW -> LW : Открыть MainWindow
    LW --> U : Главное окно приложения
    deactivate LW
end
@enduml
""", "plantuml", "sequence_1.png")

# ============================================================
# 3. SEQUENCE 2 - CRUD Equipment
# ============================================================
def gen_seq2():
    print("[3/10] Sequence 2 (CRUD Equipment)...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam sequenceMessageAlign center
skinparam defaultFontName "Segoe UI"

actor "Менеджер" as U
participant "EquipmentPage" as EP
participant "EquipmentViewModel" as VM
participant "EquipmentDialog" as DLG
database "PostgreSQL" as DB

== Загрузка данных ==
U -> EP : Переход на страницу "Техника"
activate EP
EP -> VM : new EquipmentViewModel()
activate VM
VM -> DB : SELECT * FROM equipment\nINCLUDE Category, Status
activate DB
DB --> VM : List<Equipment>
deactivate DB
VM --> EP : ObservableCollection обновлена
deactivate VM
EP --> U : Таблица техники
deactivate EP

== Добавление ==
U -> EP : Нажать "ДОБАВИТЬ"
activate EP
EP -> VM : AddCommand.Execute()
activate VM
VM -> DLG : new EquipmentDialog()
activate DLG
DLG -> DB : SELECT * FROM categories, statuses
activate DB
DB --> DLG : Справочники
deactivate DB
DLG --> U : Диалог добавления
U -> DLG : Заполнить поля, "СОХРАНИТЬ"
DLG --> VM : DialogResult = true, ResultEquipment
deactivate DLG
VM -> DB : INSERT INTO equipment (...)
activate DB
DB --> VM : OK
deactivate DB
VM -> VM : LoadData()
VM --> EP : Таблица обновлена
deactivate VM
EP --> U : Новая запись в таблице
deactivate EP

== Удаление ==
U -> EP : Выбрать строку, "УДАЛИТЬ"
activate EP
EP -> VM : DeleteCommand.Execute()
activate VM
VM -> DB : SELECT COUNT(*) FROM rentals\nWHERE equipment_id=? AND status_id=1
activate DB
DB --> VM : active_count
deactivate DB
alt Есть активные аренды
    VM --> U : MessageBox "Нельзя удалить"
else Нет активных аренд
    VM --> U : MessageBox "Подтвердите удаление"
    U --> VM : Да
    VM -> DB : DELETE FROM equipment WHERE id=?
    activate DB
    DB --> VM : OK
    deactivate DB
    VM --> EP : Таблица обновлена
end
deactivate VM
deactivate EP
@enduml
""", "plantuml", "sequence_2.png")

# ============================================================
# 4. SEQUENCE 3 - Rental lifecycle
# ============================================================
def gen_seq3():
    print("[4/10] Sequence 3 (Rental)...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam sequenceMessageAlign center
skinparam defaultFontName "Segoe UI"

actor "Менеджер" as U
participant "RentalsPage" as RP
participant "RentalViewModel" as VM
participant "RentalDialog" as DLG
database "PostgreSQL" as DB

== Оформление аренды ==
U -> RP : Нажать "НОВАЯ АРЕНДА"
activate RP
RP -> VM : NewRentalCommand.Execute()
activate VM
VM -> DLG : new RentalDialog()
activate DLG
DLG -> DB : SELECT * FROM clients\nSELECT * FROM equipment WHERE status_id=1
activate DB
DB --> DLG : Клиенты, Доступная техника
deactivate DB
DLG --> U : Диалог оформления
U -> DLG : Выбрать клиента, технику, даты
DLG -> DLG : RecalcCost()\ndays * daily_rate
DLG --> U : Итого: 52 500 руб.
U -> DLG : Нажать "ОФОРМИТЬ"
DLG --> VM : ResultRental (StatusId=1)
deactivate DLG
VM -> DB : INSERT INTO rentals (...)
activate DB
note right of DB : Триггер trg_rental_equipment_busy\nавтоматически обновляет\nequipment.status_id = 2
DB --> VM : OK
deactivate DB
VM --> RP : Таблица обновлена
deactivate VM
RP --> U : Аренда создана
deactivate RP

== Завершение аренды ==
U -> RP : Выбрать активную аренду, "ЗАВЕРШИТЬ"
activate RP
RP -> VM : CompleteCommand.Execute()
activate VM
VM --> U : MessageBox "Завершить аренду?"
U --> VM : Да
VM -> DB : UPDATE rentals SET status_id=2 WHERE id=?
activate DB
note right of DB : Триггер trg_rental_restore_equipment\nавтоматически обновляет\nequipment.status_id = 1
DB --> VM : OK
deactivate DB
VM --> RP : Таблица обновлена
deactivate VM
RP --> U : Статус: Завершена
deactivate RP
@enduml
""", "plantuml", "sequence_3.png")

# ============================================================
# 5. ACTIVITY DIAGRAM
# ============================================================
def gen_activity():
    print("[5/10] Activity...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam defaultFontName "Segoe UI"

start
:Запуск приложения;
:Отображение формы входа;

repeat
    :Ввод логина и пароля;
    :Поиск пользователя в БД;
    if (Пользователь найден?) then (нет)
        :Сообщение "Пользователь не найден";
    elseif (Аккаунт активен?) then (нет)
        :Сообщение "Аккаунт заблокирован";
    elseif (Пароль верный?) then (нет)
        :Сообщение "Неверный пароль";
    else (да)
    endif
repeat while (Авторизация не пройдена?) is (да)

:Определение роли пользователя;
:Загрузка MainWindow с навигацией по роли;

fork
    :Модуль "Техника"\n(CRUD, фильтрация);
fork again
    :Модуль "Клиенты"\n(CRUD, поиск);
fork again
    :Модуль "Аренда"\n(создание, завершение, отмена);
fork again
    if (Роль = Admin или Manager?) then (да)
        :Модуль "Отчёты"\n(выручка, загруженность, топ);
    else (нет)
        :Раздел скрыт;
    endif
fork again
    if (Роль = Admin?) then (да)
        :Модуль "Пользователи"\n(CRUD, блокировка);
    else (нет)
        :Раздел скрыт;
    endif
end fork

:Выход из системы;
stop
@enduml
""", "plantuml", "activity.png")

# ============================================================
# 6. IDEF0 Context (A-0)
# ============================================================
def gen_idef0_context():
    print("[6/10] IDEF0 Context...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam defaultTextAlignment center
skinparam rectangleBorderColor #333333
skinparam rectangleBackgroundColor #D6EAF8
skinparam arrowColor #333333
skinparam defaultFontName "Segoe UI"

title IDEF0 -- Контекстная диаграмма (A-0)\nToolDrive: Управление арендой строительной техники

rectangle "A0\n\n**Управление арендой\nстроительной техники\nи оборудования**" as A0 #D6EAF8

' ВХОДЫ (слева)
rectangle "Заявки на аренду" as I1 #white
rectangle "Данные клиентов" as I2 #white
rectangle "Информация о технике" as I3 #white

I1 -right-> A0
I2 -right-> A0
I3 -right-> A0

' ВЫХОДЫ (справа)
rectangle "Договоры аренды" as O1 #white
rectangle "Отчёты и аналитика" as O2 #white
rectangle "Журнал операций" as O3 #white

A0 -right-> O1
A0 -right-> O2
A0 -right-> O3

' УПРАВЛЕНИЕ (сверху)
rectangle "Политика компании\nи тарифы" as C1 #white
rectangle "ФЗ-152\nо персональных данных" as C2 #white

C1 -down-> A0
C2 -down-> A0

' МЕХАНИЗМЫ (снизу)
rectangle "WPF-приложение\nToolDrive" as M1 #white
rectangle "PostgreSQL 17\n(СУБД)" as M2 #white
rectangle "Персонал\n(Admin/Manager/Operator)" as M3 #white

M1 -up-> A0
M2 -up-> A0
M3 -up-> A0
@enduml
""", "plantuml", "idef0_context.png")

# ============================================================
# 7. IDEF0 Decomposition (A0)
# ============================================================
def gen_idef0_decomp():
    print("[7/10] IDEF0 Decomposition...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam defaultTextAlignment center
skinparam rectangleBorderColor #333333
skinparam arrowColor #333333
skinparam defaultFontName "Segoe UI"

title IDEF0 -- Декомпозиция (A0)\nToolDrive: Управление арендой

rectangle "A1\n\n**Управление\nтехникой и\nсправочниками**" as A1 #D6EAF8
rectangle "A2\n\n**Управление\nклиентской\nбазой**" as A2 #D6EAF8
rectangle "A3\n\n**Оформление\nи ведение\nаренды**" as A3 #D6EAF8
rectangle "A4\n\n**Аналитика\nи отчётность**" as A4 #D6EAF8

' Входы слева
rectangle "Информация\nо технике" as I1 #white
rectangle "Данные\nклиентов" as I2 #white
rectangle "Заявки\nна аренду" as I3 #white

I1 -right-> A1
I2 -right-> A2
I3 -right-> A3

' Внутренние связи
A1 -right-> A3 : Каталог техники\nсо статусами
A2 -right-> A3 : База клиентов
A3 -right-> A4 : Данные\nаренд

' Выходы справа
rectangle "Актуальный\nкаталог" as O1 #white
rectangle "Договоры\nаренды" as O2 #white
rectangle "Отчёты" as O3 #white

A1 -right-> O1
A3 -down-> O2
A4 -right-> O3

' Управление сверху
rectangle "Тарифная политика" as C1 #white
rectangle "Ролевая модель доступа" as C2 #white

C1 -down-> A3
C2 -down-> A1
C2 -down-> A2

' Механизмы снизу
rectangle "EF Core + PostgreSQL" as M1 #white
rectangle "WPF + MVVM" as M2 #white

M1 -up-> A1
M1 -up-> A2
M2 -up-> A3
M2 -up-> A4
@enduml
""", "plantuml", "idef0_decomp.png")

# ============================================================
# 8. COMPONENT DIAGRAM
# ============================================================
def gen_component():
    print("[8/10] Component...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam componentStyle rectangle
skinparam defaultFontName "Segoe UI"

package "Слой представления (Views)" #E8F5E9 {
    [LoginWindow] as LW
    [RegisterWindow] as RW
    [MainWindow] as MW
    [Pages\n(Equipment, Clients,\nRentals, Reports, Users)] as Pages
    [Dialogs\n(Equipment, Client,\nRental, User, ChangePassword)] as Dialogs
}

package "Слой бизнес-логики (ViewModels)" #E3F2FD {
    [LoginViewModel] as LVM
    [MainViewModel] as MVM
    [EquipmentViewModel] as EVM
    [ClientViewModel] as CVM
    [RentalViewModel] as RVM
    [ReportsViewModel] as RepVM
    [UsersViewModel] as UVM
}

package "Сервисы" #FFF3E0 {
    [AppSession\n(RBAC)] as Auth
    [NavigationService] as Nav
    [RoleVisibilityConverter] as RVC
}

package "Слой данных (Data)" #FCE4EC {
    [AppDbContext\n(Entity Framework Core 8)] as DB
    [Models\n(User, Equipment, Client,\nRental, Category, Role...)] as Models
}

database "PostgreSQL 17" as PG #F3E5F5

' Связи
LW --> LVM
MW --> MVM
Pages --> EVM
Pages --> CVM
Pages --> RVM
Pages --> RepVM
Pages --> UVM
Dialogs --> DB

LVM --> Auth
LVM --> DB
MVM --> Auth
MVM --> Nav
EVM --> DB
CVM --> DB
RVM --> DB
RepVM --> DB
UVM --> DB

Auth --> Models
DB --> Models
DB --> PG

RVC --> Auth
@enduml
""", "plantuml", "component.png")

# ============================================================
# 9. CLASS DIAGRAM
# ============================================================
def gen_class():
    print("[9/10] Class Diagram...")
    render(r"""
@startuml
skinparam shadowing false
skinparam backgroundColor white
skinparam classAttributeIconSize 0
skinparam defaultFontName "Segoe UI"
skinparam classFontSize 12

package "Models" #E8F5E9 {
    class User {
        - Id : int
        - Login : string
        - PasswordHash : string
        - FullName : string
        - RoleId : int
        - IsActive : bool
        - LastLoginAt : DateTime?
        - CreatedAt : DateTime?
    }

    class Role {
        - Id : int
        - Name : string
    }

    class Equipment {
        - Id : int
        - Name : string
        - CategoryId : int
        - Description : string?
        - DailyRate : decimal
        - StatusId : int
        - CreatedAt : DateTime?
    }

    class Category {
        - Id : int
        - Name : string
    }

    class EquipmentStatus {
        - Id : int
        - Name : string
    }

    class Client {
        - Id : int
        - FullName : string
        - Phone : string?
        - Email : string?
        - PassportData : string?
        - ClientType : string
        - CompanyName : string?
        - CreatedAt : DateTime?
    }

    class Rental {
        - Id : int
        - ClientId : int
        - EquipmentId : int
        - StartDate : DateOnly
        - EndDate : DateOnly
        - TotalCost : decimal
        - StatusId : int
        - CreatedBy : int?
        - CreatedAt : DateTime?
    }

    class RentalStatus {
        - Id : int
        - Name : string
    }
}

package "ViewModels" #E3F2FD {
    abstract class BaseViewModel {
        + OnPropertyChanged(name)
        + SetProperty(ref field, value)
    }

    class LoginViewModel {
        - Login : string
        - Password : string
        - ErrorMessage : string
        + LoginCommand : ICommand
        + ExecuteLoginAsync() : Task
    }

    class EquipmentViewModel {
        - Equipment : ObservableCollection
        - SelectedEquipment : Equipment?
        + AddCommand : ICommand
        + EditCommand : ICommand
        + DeleteCommand : ICommand
    }

    class RentalViewModel {
        - Rentals : ObservableCollection
        - SelectedRental : Rental?
        + NewRentalCommand : ICommand
        + CompleteCommand : ICommand
    }

    class ReportsViewModel {
        - TotalRevenue : decimal
        - RevenueChart : PlotModel
        + RefreshCommand : ICommand
        + CalcRevenueCommand : ICommand
    }
}

package "Services" #FFF3E0 {
    class AppSession << static >> {
        + CurrentUser : User?
        + CurrentRole : string
        + IsAdmin : bool
        + IsManager : bool
        + Login(user, role)
        + Logout()
    }
}

package "Data" #FCE4EC {
    class AppDbContext {
        + Users : DbSet<User>
        + Equipment : DbSet<Equipment>
        + Clients : DbSet<Client>
        + Rentals : DbSet<Rental>
        + Categories : DbSet<Category>
        + Roles : DbSet<Role>
        # OnModelCreating(builder)
    }
}

' Relations - Models
Role "1" -- "*" User
Category "1" -- "*" Equipment
EquipmentStatus "1" -- "*" Equipment
Client "1" -- "*" Rental
Equipment "1" -- "*" Rental
RentalStatus "1" -- "*" Rental
User "1" -- "*" Rental : created_by

' Relations - ViewModels
BaseViewModel <|-- LoginViewModel
BaseViewModel <|-- EquipmentViewModel
BaseViewModel <|-- RentalViewModel
BaseViewModel <|-- ReportsViewModel

LoginViewModel --> AppSession
EquipmentViewModel --> AppDbContext
RentalViewModel --> AppDbContext
ReportsViewModel --> AppDbContext
AppDbContext --> User
AppDbContext --> Equipment
AppDbContext --> Client
AppDbContext --> Rental
@enduml
""", "plantuml", "class_diagram.png")

# ============================================================
# 10. ERD (Mermaid)
# ============================================================
def gen_erd():
    print("[10/10] ERD (Mermaid)...")
    render("""erDiagram
    roles {
        int id PK
        string name
    }

    equipment_statuses {
        int id PK
        string name
    }

    rental_statuses {
        int id PK
        string name
    }

    categories {
        int id PK
        string name
    }

    users {
        int id PK
        string login
        string password_hash
        string full_name
        int role_id FK
        boolean is_active
        datetime last_login_at
        datetime created_at
    }

    clients {
        int id PK
        string full_name
        string phone
        string email
        string passport_data
        string client_type
        string company_name
        datetime created_at
    }

    equipment {
        int id PK
        string name
        int category_id FK
        text description
        decimal daily_rate
        int status_id FK
        datetime created_at
    }

    rentals {
        int id PK
        int client_id FK
        int equipment_id FK
        date start_date
        date end_date
        decimal total_cost
        int status_id FK
        int created_by FK
        datetime created_at
    }

    audit_log {
        int id PK
        string table_name
        string operation
        int record_id
        text old_data
        text new_data
        string changed_by
        datetime changed_at
    }

    roles ||--o{ users : "has"
    categories ||--o{ equipment : "contains"
    equipment_statuses ||--o{ equipment : "defines"
    clients ||--o{ rentals : "makes"
    equipment ||--o{ rentals : "rented in"
    rental_statuses ||--o{ rentals : "has"
    users ||--o{ rentals : "created by"
""", "mermaid", "erd.png")

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("Generating 10 diagrams via kroki.io...")
    print()
    gen_use_case()
    gen_seq1()
    gen_seq2()
    gen_seq3()
    gen_activity()
    gen_idef0_context()
    gen_idef0_decomp()
    gen_component()
    gen_class()
    gen_erd()
    print()
    print("Done. Check diagrams/ folder.")
