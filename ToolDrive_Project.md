# ToolDrive — Руководство по разработке

## О проекте

**ToolDrive** — десктоп-приложение для автоматизации аренды строительной техники и профессионального оборудования. Система позволяет вести учёт техники, оформлять аренду, управлять клиентской базой и формировать отчёты.

---

## Технологический стек

| Слой | Технология |
|------|-----------|
| UI | WPF (.NET 8) |
| Архитектура | MVVM (без сторонних фреймворков) |
| ORM | Entity Framework Core 8 (DB First) |
| БД | PostgreSQL 16 |
| Провайдер | Npgsql.EntityFrameworkCore.PostgreSQL |
| Иконки | Material Design Icons (MaterialDesignThemes) |
| Диаграммы (отчёты) | LiveChartsCore.SkiaSharp.WPF |

### NuGet пакеты

```
Microsoft.EntityFrameworkCore
Microsoft.EntityFrameworkCore.Design
Npgsql.EntityFrameworkCore.PostgreSQL
MaterialDesignThemes
LiveChartsCore.SkiaSharp.WPF
BCrypt.Net-Next
```

---

## Функционал приложения

### Роли пользователей
- **Администратор** — полный доступ: управление пользователями, справочниками, отчёты
- **Менеджер** — работа с клиентами, оформление аренды, просмотр отчётов
- **Оператор** — только просмотр каталога и активных аренд

### Модули

**1. Авторизация**
Окно входа с логином и паролем. Пароль хранится в виде BCrypt-хеша. После входа — загрузка главного окна с меню в зависимости от роли.

**2. Каталог техники**
Список оборудования с фильтрацией по категории и статусу. CRUD для администратора. Поля: название, категория, описание, стоимость аренды в день, текущий статус (Доступна / В аренде / На обслуживании).

**3. Клиенты**
Список клиентов с поиском по имени/телефону. CRUD для менеджера и администратора. Физические и юридические лица.

**4. Аренда**
Оформление новой аренды: выбор клиента, выбор техники (только доступной), даты начала и конца, автоматический расчёт стоимости. Смена статуса аренды (Активна → Завершена / Отменена) автоматически меняет статус техники.

**5. Отчёты и аналитика**
- Активные аренды на текущую дату
- Выручка за период (день/неделя/месяц)
- Загруженность техники (% времени в аренде)
- Топ клиентов по количеству аренд

---

## Структура проекта

```
ToolDrive/
├── Models/              # EF Core сущности (генерируются из БД)
├── Data/
│   └── AppDbContext.cs  # DbContext
├── ViewModels/
│   ├── Base/
│   │   ├── BaseViewModel.cs      # INotifyPropertyChanged
│   │   └── RelayCommand.cs       # ICommand
│   ├── LoginViewModel.cs
│   ├── MainViewModel.cs
│   ├── EquipmentViewModel.cs
│   ├── ClientViewModel.cs
│   ├── RentalViewModel.cs
│   └── ReportsViewModel.cs
├── Views/
│   ├── LoginWindow.xaml
│   ├── MainWindow.xaml
│   └── Pages/
│       ├── EquipmentPage.xaml
│       ├── ClientsPage.xaml
│       ├── RentalsPage.xaml
│       └── ReportsPage.xaml
├── Services/
│   └── NavigationService.cs
└── App.xaml
```

---

## Инструкции для Claude Code

Используй эти промпты последовательно. Каждый промпт — отдельная сессия или задача.

---

### Шаг 1 — Создание проекта и подключение к БД

```
Создай WPF проект ToolDrive на .NET 8.

Установи NuGet пакеты:
- Microsoft.EntityFrameworkCore
- Microsoft.EntityFrameworkCore.Design
- Npgsql.EntityFrameworkCore.PostgreSQL
- BCrypt.Net-Next

Строка подключения к PostgreSQL:
Host=localhost;Database=tooldrive;Username=postgres;Password=YOUR_PASSWORD

Сгенерируй DbContext и модели из существующей БД командой:
dotnet ef dbcontext scaffold "Host=localhost;Database=tooldrive;Username=postgres;Password=YOUR_PASSWORD" Npgsql.EntityFrameworkCore.PostgreSQL -o Models --context AppDbContext --context-dir Data --force

Убедись что AppDbContext добавлен в App.xaml.cs через dependency injection или статический доступ.
```

---

### Шаг 2 — MVVM базовые классы

```
В проекте ToolDrive (WPF, .NET 8) создай базовые MVVM классы:

1. ViewModels/Base/BaseViewModel.cs — реализует INotifyPropertyChanged с методом OnPropertyChanged
2. ViewModels/Base/RelayCommand.cs — реализует ICommand, принимает Action<object> и Func<object, bool>

Никаких сторонних MVVM-фреймворков не использовать.
```

---

### Шаг 3 — Авторизация

```
В проекте ToolDrive (WPF, MVVM, EF Core, PostgreSQL) реализуй модуль авторизации:

Модели в БД: users (id, login, password_hash, role_id), roles (id, name)

Создай:
1. LoginViewModel.cs — свойства Login, Password, ErrorMessage; команда LoginCommand
   - Проверяет логин в БД, верифицирует пароль через BCrypt.Verify()
   - При успехе сохраняет текущего пользователя в статическом CurrentUser и открывает MainWindow
2. LoginWindow.xaml — форма входа с полями логин и пароль (PasswordBox), кнопка "Войти", текст ошибки

Статический класс AppSession с полями: CurrentUser (объект Users), CurrentRole (string).
```

---

### Шаг 4 — Главное окно с навигацией

```
В проекте ToolDrive (WPF, MVVM) создай главное окно с боковым меню и навигацией между страницами.

Требования:
1. MainWindow.xaml — левое боковое меню с кнопками: Техника, Клиенты, Аренда, Отчёты, (Пользователи — только для Admin)
2. Правая часть — Frame или ContentControl для отображения текущей страницы
3. MainViewModel.cs — команды навигации, свойство CurrentPage, отображение имени и роли текущего пользователя
4. Пункты меню скрыты/показаны в зависимости от роли из AppSession.CurrentRole

Используй MaterialDesignThemes для стилизации.
```

---

### Шаг 5 — Модуль техники

```
В проекте ToolDrive (WPF, MVVM, EF Core) создай модуль каталога техники.

Таблицы в БД: equipment (id, name, category_id, description, daily_rate, status_id), categories (id, name), equipment_statuses (id, name)

Создай:
1. EquipmentPage.xaml — DataGrid со столбцами: Название, Категория, Описание, Ставка/день, Статус
   - Фильтры: ComboBox по категории, ComboBox по статусу, TextBox поиск по названию
   - Кнопки: Добавить, Редактировать, Удалить (Удалить и Добавить — только для Admin)
2. EquipmentViewModel.cs — загрузка данных, фильтрация, CRUD операции
3. Диалоговое окно добавления/редактирования техники (отдельный Window или диалог)

Удаление запрещать если у техники есть активные аренды.
```

---

### Шаг 6 — Модуль клиентов

```
В проекте ToolDrive (WPF, MVVM, EF Core) создай модуль управления клиентами.

Таблица в БД: clients (id, full_name, phone, email, passport_data, client_type, company_name)

Создай:
1. ClientsPage.xaml — DataGrid: ФИО/Организация, Телефон, Email, Тип (физ./юр. лицо)
   - Поиск по имени и телефону
   - Кнопки: Добавить, Редактировать, Удалить
2. ClientsViewModel.cs — загрузка, поиск, CRUD
3. Диалог добавления/редактирования клиента с переключением типа (физ/юр)

При выборе "Юридическое лицо" показывать поле "Название компании".
```

---

### Шаг 7 — Модуль аренды

```
В проекте ToolDrive (WPF, MVVM, EF Core) создай модуль оформления аренды.

Таблицы: rentals (id, client_id, equipment_id, start_date, end_date, total_cost, status_id, created_by), rental_statuses (id, name)

Создай:
1. RentalsPage.xaml — DataGrid активных и завершённых аренд
   - Столбцы: Клиент, Техника, Дата начала, Дата конца, Стоимость, Статус
   - Фильтр по статусу и периоду дат
   - Кнопки: Новая аренда, Завершить, Отменить
2. RentalsViewModel.cs — логика загрузки, смены статусов
3. Диалог новой аренды:
   - ComboBox выбора клиента (поиск по имени)
   - ComboBox выбора техники (только со статусом "Доступна")
   - DatePicker начала и конца
   - Автоматический расчёт total_cost = daily_rate * количество_дней
4. При завершении/отмене аренды — статус техники обновляется обратно на "Доступна"
5. При создании аренды — статус техники меняется на "В аренде"
```

---

### Шаг 8 — Модуль отчётов

```
В проекте ToolDrive (WPF, MVVM, EF Core, LiveChartsCore) создай модуль отчётов.

Создай ReportsPage.xaml и ReportsViewModel.cs с четырьмя отчётами:

1. Активные аренды — DataGrid текущих аренд (end_date >= today, status = Активна)
2. Выручка за период — два DatePicker (от/до), сумма total_cost по завершённым арендам, вывод числом и столбчатой диаграммой по дням (LiveCharts)
3. Загруженность техники — таблица: название техники, количество аренд, суммарных дней в аренде
4. Топ клиентов — таблица: клиент, количество аренд, общая сумма

Каждый отчёт переключается через TabControl или RadioButton.
```

---

### Шаг 9 — Финальная полировка

```
В проекте ToolDrive (WPF) выполни финальную доработку:

1. Добавь глобальную обработку исключений в App.xaml.cs (Application.DispatcherUnhandledException)
2. Во всех ViewModel добавь свойство IsLoading (bool) — при загрузке данных показывать ProgressBar
3. Все операции с БД оберни в try/catch, при ошибке показывай MessageBox с текстом ошибки
4. В главном меню отображай: имя пользователя, его роль, кнопку "Выйти" (очищает AppSession, открывает LoginWindow)
5. Проверь что все ComboBox и DataGrid корректно обновляются после CRUD операций (ObservableCollection)
```

---

## Советы

- **Порядок шагов строго соблюдай** — каждый шаг зависит от предыдущего.
- **После каждого шага проверяй** что приложение компилируется и запускается.
- **Строка подключения** — вынеси в `appsettings.json`, не хардкодь в коде.
- **DB First** — после любых изменений в схеме БД повторяй команду `scaffold` с флагом `--force`.
- **Тестовые данные** — залей их в БД до начала разработки UI, это сильно упрощает отладку.
