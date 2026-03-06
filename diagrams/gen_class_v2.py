# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches

fig, ax = plt.subplots(1, 1, figsize=(28, 22))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 28)
ax.set_ylim(0, 22)
ax.set_aspect('equal')
ax.axis('off')

# Title
ax.text(14, 21.5, 'Диаграмма классов', fontsize=20, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(14, 21.0, 'Архитектура MVVM  |  WPF .NET 8  |  Entity Framework Core', fontsize=12, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

# ============ HELPER FUNCTIONS ============

def draw_class_box(ax, x, y, name, stereotype, attrs, methods, w, color):
    """Draw a UML class box. Returns dict with connection points."""
    line_h = 0.28
    stereo_h = 0.22 if stereotype else 0
    header_h = 0.55 + stereo_h
    attr_h = len(attrs) * line_h + 0.2 if attrs else 0.3
    meth_h = len(methods) * line_h + 0.2 if methods else 0.3
    total_h = header_h + attr_h + meth_h

    # Shadow
    ax.add_patch(FancyBboxPatch((x + 0.06, y - total_h - 0.06), w, total_h,
                                boxstyle="round,pad=0.08", facecolor='#D5D8DC', edgecolor='none', zorder=1))

    # Body background
    ax.add_patch(FancyBboxPatch((x, y - total_h), w, total_h,
                                boxstyle="round,pad=0.08", facecolor='white', edgecolor=color,
                                linewidth=1.8, zorder=2))

    # Header fill
    ax.add_patch(plt.Rectangle((x + 0.08, y - header_h), w - 0.16, header_h - 0.08,
                               facecolor=color, edgecolor='none', zorder=3))
    # Top rounded corners cover
    ax.add_patch(FancyBboxPatch((x, y - header_h), w, header_h,
                                boxstyle="round,pad=0.08", facecolor=color, edgecolor=color,
                                linewidth=1.8, zorder=3))
    # Re-cover bottom of header to be square
    ax.add_patch(plt.Rectangle((x, y - header_h), w, header_h * 0.4,
                               facecolor=color, edgecolor='none', zorder=3))

    # Stereotype
    text_y = y
    if stereotype:
        text_y -= 0.2
        ax.text(x + w/2, text_y, stereotype, fontsize=7.5, ha='center', va='center',
                fontstyle='italic', color=(1, 1, 1, 0.7), fontfamily='DejaVu Sans', zorder=4)
        text_y -= 0.35
    else:
        text_y -= header_h / 2

    # Class name
    ax.text(x + w/2, text_y, name, fontsize=10.5, ha='center', va='center',
            fontweight='bold', color='white', fontfamily='DejaVu Sans', zorder=4)

    # Separator after header
    sep1_y = y - header_h
    ax.plot([x + 0.08, x + w - 0.08], [sep1_y, sep1_y], color=color, linewidth=1, zorder=3)

    # Attributes
    for i, attr in enumerate(attrs):
        ay = sep1_y - 0.12 - i * line_h - line_h/2
        ax.text(x + 0.18, ay, attr, fontsize=7.5, ha='left', va='center',
                color='#2C3E50', fontfamily='DejaVu Sans', zorder=3)

    # Separator between attrs and methods
    sep2_y = sep1_y - attr_h
    ax.plot([x + 0.08, x + w - 0.08], [sep2_y, sep2_y], color='#D5D8DC', linewidth=0.8, zorder=3)

    # Methods
    for i, meth in enumerate(methods):
        my = sep2_y - 0.12 - i * line_h - line_h/2
        ax.text(x + 0.18, my, meth, fontsize=7.5, ha='left', va='center',
                color='#566573', fontfamily='DejaVu Sans', zorder=3)

    return {
        'cx': x + w/2, 'cy': y - total_h/2,
        'top': (x + w/2, y),
        'bottom': (x + w/2, y - total_h),
        'left': (x, y - total_h/2),
        'right': (x + w, y - total_h/2),
        'x': x, 'y': y, 'w': w, 'h': total_h,
    }

def draw_package(ax, x, y, w, h, name, color):
    tab_w = len(name) * 0.14 + 0.8
    # Tab
    ax.add_patch(FancyBboxPatch((x, y + h), tab_w, 0.4, boxstyle="round,pad=0.05",
                                facecolor=color, edgecolor=color, alpha=0.25, linewidth=1.2, zorder=1))
    ax.text(x + tab_w/2, y + h + 0.2, name, fontsize=9, ha='center', va='center',
            fontweight='bold', color=color, fontfamily='DejaVu Sans', zorder=2)
    # Box
    ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, edgecolor=color,
                               alpha=0.04, linewidth=1.5, linestyle='--', zorder=0))

def draw_relation(ax, p1, p2, style='-', color='#7F8C8D', lw=1.3, zorder=1):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=lw, linestyle=style, zorder=zorder)

def draw_inherit_arrow(ax, child_pt, parent_pt, color='#7F8C8D'):
    """Solid line + hollow triangle at parent (UML inheritance)."""
    ax.annotate('', xy=parent_pt, xytext=child_pt,
                arrowprops=dict(arrowstyle='-|>', facecolor='white', edgecolor=color,
                               lw=1.5, shrinkA=0, shrinkB=0), zorder=2)

def draw_assoc(ax, p1, p2, label1='', label2='', color='#7F8C8D'):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=1.2, zorder=1)
    if label1:
        dx = p2[0] - p1[0]; dy = p2[1] - p1[1]
        d = (dx**2 + dy**2)**0.5
        if d > 0:
            nx, ny = -dy/d*0.2, dx/d*0.2
            ax.text(p1[0]+dx*0.08+nx, p1[1]+dy*0.08+ny, label1, fontsize=8,
                    ha='center', va='center', fontweight='bold', color='#C0392B',
                    fontfamily='DejaVu Sans', zorder=5)
    if label2:
        dx = p2[0] - p1[0]; dy = p2[1] - p1[1]
        d = (dx**2 + dy**2)**0.5
        if d > 0:
            nx, ny = -dy/d*0.2, dx/d*0.2
            ax.text(p2[0]-dx*0.08+nx, p2[1]-dy*0.08+ny, label2, fontsize=8,
                    ha='center', va='center', fontweight='bold', color='#C0392B',
                    fontfamily='DejaVu Sans', zorder=5)

# ============ PACKAGES ============
draw_package(ax, 0.3, 4.5, 12.5, 15.2, 'Models', '#27AE60')
draw_package(ax, 13.5, 0.3, 14.2, 19.5, 'ViewModels + Services', '#2C5F8A')

# ============ MODEL CLASSES ============

role = draw_class_box(ax, 0.8, 19.2, 'Role', None,
    ['+ Id : int', '+ Name : string'],
    ['+ Users : ICollection<User>'],
    w=3.8, color='#8E44AD')

user = draw_class_box(ax, 5.5, 19.2, 'User', None,
    ['+ Id : int', '+ Login : string', '+ PasswordHash : string',
     '+ FullName : string', '+ RoleId : int', '+ IsActive : bool',
     '+ LastLoginAt : DateTime?', '+ CreatedAt : DateTime?'],
    ['+ Role : Role', '+ Rentals : ICollection<Rental>'],
    w=4.5, color='#2C5F8A')

category = draw_class_box(ax, 0.8, 14.5, 'Category', None,
    ['+ Id : int', '+ Name : string'],
    ['+ Equipment : ICollection<Equipment>', '+ ToString() : string'],
    w=4.2, color='#16A085')

equipment = draw_class_box(ax, 6.0, 14.5, 'Equipment', None,
    ['+ Id : int', '+ Name : string', '+ CategoryId : int',
     '+ Description : string?', '+ DailyRate : decimal', '+ StatusId : int'],
    ['+ Category : Category', '+ Status : EquipmentStatus',
     '+ Rentals : ICollection<Rental>'],
    w=4.5, color='#C0392B')

eq_status = draw_class_box(ax, 0.8, 10.2, 'EquipmentStatus', None,
    ['+ Id : int', '+ Name : string'],
    ['+ Equipment : ICollection<Equipment>'],
    w=4.2, color='#2980B9')

client = draw_class_box(ax, 0.8, 7.2, 'Client', None,
    ['+ Id : int', '+ FullName : string', '+ Phone : string?',
     '+ Email : string?', '+ ClientType : string', '+ CompanyName : string?'],
    ['+ Rentals : ICollection<Rental>'],
    w=4.2, color='#27AE60')

rental = draw_class_box(ax, 6.0, 9.5, 'Rental', None,
    ['+ Id : int', '+ ClientId : int', '+ EquipmentId : int',
     '+ StartDate : DateOnly', '+ EndDate : DateOnly',
     '+ TotalCost : decimal', '+ StatusId : int', '+ CreatedBy : int?'],
    ['+ Client : Client', '+ Equipment : Equipment',
     '+ Status : RentalStatus', '+ CreatedByNavigation : User'],
    w=4.5, color='#E67E22')

rental_status = draw_class_box(ax, 0.8, 4.8, 'RentalStatus', None,
    ['+ Id : int', '+ Name : string'],
    ['+ Rentals : ICollection<Rental>'],
    w=4.2, color='#D35400')

# ============ VIEWMODEL CLASSES ============

base_vm = draw_class_box(ax, 14, 19.2, 'BaseViewModel', '<< abstract >>',
    ['# PropertyChanged : event'],
    ['# OnPropertyChanged(name)', '# SetProperty<T>(ref, val)'],
    w=4.3, color='#2C3E50')

relay_cmd = draw_class_box(ax, 19.5, 19.2, 'RelayCommand', '<< ICommand >>',
    ['- _execute : Action<object?>', '- _canExecute : Predicate?'],
    ['+ Execute(param)', '+ CanExecute(param) : bool'],
    w=4.3, color='#2C3E50')

login_vm = draw_class_box(ax, 14, 15.2, 'LoginViewModel', None,
    ['+ Login : string', '+ Password : string',
     '+ ErrorMessage : string', '+ IsLoading : bool'],
    ['+ LoginCommand : ICommand', '- ExecuteLoginAsync()'],
    w=4.3, color='#E74C3C')

main_vm = draw_class_box(ax, 19.5, 15.2, 'MainViewModel', None,
    ['+ CurrentPage : Page', '+ CurrentPageName : string',
     '+ ShowReports : bool', '+ ShowUsers : bool'],
    ['+ NavigateCommand : ICommand', '+ LogoutCommand : ICommand',
     '+ ChangePasswordCommand'],
    w=4.3, color='#2C5F8A')

eq_vm = draw_class_box(ax, 14, 10.8, 'EquipmentViewModel', None,
    ['+ Equipment : ObservableCollection', '+ Categories : ObservableCollection',
     '+ SearchText : string', '+ CanAddEdit : bool', '+ CanDelete : bool'],
    ['+ AddCommand : ICommand', '+ EditCommand : ICommand',
     '+ DeleteCommand : ICommand', '- LoadData()', '- ApplyFilter()'],
    w=4.8, color='#27AE60')

client_vm = draw_class_box(ax, 19.5, 10.8, 'ClientViewModel', None,
    ['+ Clients : ObservableCollection', '+ SearchText : string',
     '+ CanAddEdit : bool', '+ CanDelete : bool'],
    ['+ AddCommand : ICommand', '+ EditCommand : ICommand',
     '+ DeleteCommand : ICommand', '- LoadData()'],
    w=4.3, color='#27AE60')

rental_vm = draw_class_box(ax, 14, 6.2, 'RentalViewModel', None,
    ['+ Rentals : ObservableCollection', '+ SelectedStatus : RentalStatus',
     '+ DateFrom / DateTo : DateTime?', '+ CanComplete : bool'],
    ['+ NewRentalCommand : ICommand', '+ CompleteCommand : ICommand',
     '+ CancelRentalCommand : ICommand', '- ChangeStatus(rental, id)'],
    w=4.8, color='#E67E22')

reports_vm = draw_class_box(ax, 19.5, 6.2, 'ReportsViewModel', None,
    ['+ ActiveRentals : ObservableCollection', '+ TotalRevenue : decimal',
     '+ RevenueChart : PlotModel', '+ Utilization : ObservableCollection'],
    ['+ RefreshCommand : ICommand', '+ CalcRevenueCommand : ICommand'],
    w=4.8, color='#9B59B6')

users_vm = draw_class_box(ax, 14, 2.2, 'UsersViewModel', None,
    ['+ Users : ObservableCollection<User>'],
    ['+ AddCommand : ICommand', '+ EditCommand : ICommand',
     '+ ToggleBlockCommand : ICommand', '+ DeleteCommand : ICommand'],
    w=4.8, color='#8E44AD')

app_session = draw_class_box(ax, 20, 2.5, 'AppSession', '<< static >>',
    ['+ CurrentUser : User?', '+ CurrentRole : string',
     '+ IsAdmin : bool', '+ IsAdminOrManager : bool'],
    ['+ Login(user, role)', '+ Logout()'],
    w=4.3, color='#C0392B')

# ============ RELATIONSHIPS ============

# Model associations (1:N)
draw_assoc(ax, role['right'], user['left'], '1', '*')
draw_assoc(ax, category['right'], (equipment['x'], category['cy']), '1', '*')
draw_assoc(ax, eq_status['right'], (equipment['x'], eq_status['cy']), '1', '*')
draw_assoc(ax, client['right'], rental['left'], '1', '*')
draw_assoc(ax, rental_status['right'], (rental['x'], rental_status['cy']), '1', '*')

# Equipment -> Rental
draw_assoc(ax, equipment['bottom'], (rental['cx'], rental['y']), '1', '*')

# Inheritance: BaseViewModel -> child VMs
# Draw lines from BaseViewModel bottom to each child VM top
for vm in [login_vm, main_vm]:
    draw_inherit_arrow(ax, vm['top'], base_vm['bottom'])

# For VMs further down, draw inheritance with intermediate horizontal segments
for vm in [eq_vm, client_vm]:
    mid_y = (base_vm['bottom'][1] + vm['top'][1]) / 2
    ax.plot([vm['cx'], vm['cx']], [vm['top'][1], mid_y], color='#7F8C8D', lw=1.3, zorder=1)
    ax.plot([vm['cx'], base_vm['cx']], [mid_y, mid_y], color='#7F8C8D', lw=1.3, zorder=1)
    ax.annotate('', xy=base_vm['bottom'], xytext=(base_vm['cx'], mid_y),
                arrowprops=dict(arrowstyle='-|>', facecolor='white', edgecolor='#7F8C8D',
                               lw=1.3, shrinkA=0, shrinkB=0), zorder=2)

# Dependency: VMs use AppSession (dashed)
draw_relation(ax, (users_vm['x'] + users_vm['w'], users_vm['cy']),
              (app_session['x'], app_session['cy']), style='--', color='#BDC3C7')

# ============ LEGEND ============
leg_x, leg_y = 0.5, 1.5
ax.add_patch(FancyBboxPatch((leg_x, leg_y), 8, 2.5, boxstyle="round,pad=0.15",
             facecolor='#FAFAFA', edgecolor='#CCCCCC', linewidth=1, zorder=5))
ax.text(leg_x + 4, leg_y + 2.2, 'Условные обозначения', fontsize=9, ha='center',
        va='center', fontweight='bold', color='#555', fontfamily='DejaVu Sans', zorder=6)

# Inheritance
ax.plot([leg_x + 0.3, leg_x + 1.5], [leg_y + 1.7, leg_y + 1.7], color='#7F8C8D', lw=1.5, zorder=6)
ax.annotate('', xy=(leg_x + 1.5, leg_y + 1.7), xytext=(leg_x + 0.3, leg_y + 1.7),
            arrowprops=dict(arrowstyle='-|>', facecolor='white', edgecolor='#7F8C8D', lw=1.5), zorder=6)
ax.text(leg_x + 1.8, leg_y + 1.7, 'Наследование', fontsize=8, va='center', fontfamily='DejaVu Sans', zorder=6)

# Association
ax.plot([leg_x + 0.3, leg_x + 1.5], [leg_y + 1.2, leg_y + 1.2], color='#7F8C8D', lw=1.3, zorder=6)
ax.text(leg_x + 0.1, leg_y + 1.2, '1', fontsize=8, ha='center', va='center', fontweight='bold', color='#C0392B', zorder=6)
ax.text(leg_x + 1.7, leg_y + 1.2, '*', fontsize=8, ha='center', va='center', fontweight='bold', color='#C0392B', zorder=6)
ax.text(leg_x + 2.1, leg_y + 1.2, 'Ассоциация (один-ко-многим)', fontsize=8, va='center', fontfamily='DejaVu Sans', zorder=6)

# Dependency
ax.plot([leg_x + 0.3, leg_x + 1.5], [leg_y + 0.7, leg_y + 0.7], color='#BDC3C7', lw=1.3, linestyle='--', zorder=6)
ax.text(leg_x + 1.8, leg_y + 0.7, 'Зависимость (<<use>>)', fontsize=8, va='center', fontfamily='DejaVu Sans', zorder=6)

# Color legend
colors_legend = [
    ('#2C3E50', 'Базовые / MVVM'), ('#27AE60', 'Данные / Коллекции'),
    ('#E67E22', 'Аренда'), ('#C0392B', 'Безопасность / Сессия'),
]
for i, (c, label) in enumerate(colors_legend):
    cx = leg_x + 5.0
    cy = leg_y + 1.9 - i * 0.45
    ax.add_patch(plt.Rectangle((cx, cy - 0.1), 0.3, 0.2, facecolor=c, edgecolor=c, zorder=6))
    ax.text(cx + 0.5, cy, label, fontsize=7.5, va='center', fontfamily='DejaVu Sans', zorder=6)

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/class_diagram.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: class_diagram.png")
