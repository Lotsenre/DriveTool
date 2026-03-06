import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(1, 1, figsize=(24, 18))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 24)
ax.set_ylim(0, 18)
ax.set_aspect('equal')
ax.axis('off')

ax.text(12, 17.5, 'Диаграмма классов', fontsize=18, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(12, 17.1, 'Архитектура MVVM | WPF .NET 8', fontsize=11, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

def draw_class(ax, x, y, name, attrs, methods, w=4.0, color='#2C5F8A', stereotype=None):
    line_h = 0.26
    header_h = 0.55 if not stereotype else 0.75
    attr_h = max(len(attrs) * line_h + 0.15, 0.3)
    meth_h = max(len(methods) * line_h + 0.15, 0.3)
    total_h = header_h + attr_h + meth_h

    # Shadow
    ax.add_patch(FancyBboxPatch((x - w/2 + 0.04, y - total_h - 0.04), w, total_h,
                                 boxstyle="round,pad=0.06", facecolor='#E0E0E0', edgecolor='none'))
    # Body
    ax.add_patch(FancyBboxPatch((x - w/2, y - total_h), w, total_h,
                                 boxstyle="round,pad=0.06", facecolor='white', edgecolor=color, linewidth=1.3))
    # Header
    ax.add_patch(FancyBboxPatch((x - w/2, y - header_h), w, header_h,
                                 boxstyle="round,pad=0.06", facecolor=color, edgecolor=color, linewidth=1.3))
    ax.add_patch(plt.Rectangle((x - w/2, y - header_h), w, header_h * 0.35,
                                facecolor=color, edgecolor='none'))

    if stereotype:
        ax.text(x, y - 0.18, stereotype, fontsize=7, ha='center', va='center',
                fontstyle='italic', color='#DDDDDD', fontfamily='DejaVu Sans')
        ax.text(x, y - 0.48, name, fontsize=9, ha='center', va='center',
                fontweight='bold', color='white', fontfamily='DejaVu Sans')
    else:
        ax.text(x, y - header_h/2, name, fontsize=9, ha='center', va='center',
                fontweight='bold', color='white', fontfamily='DejaVu Sans')

    # Attrs
    for i, attr in enumerate(attrs):
        ay = y - header_h - 0.1 - i * line_h - 0.13
        ax.text(x - w/2 + 0.15, ay, attr, fontsize=6.5, ha='left', va='center',
                color='#333333', fontfamily='DejaVu Sans')

    # Separator
    sep_y = y - header_h - attr_h
    ax.plot([x - w/2 + 0.05, x + w/2 - 0.05], [sep_y, sep_y], color='#DDDDDD', linewidth=0.8)

    # Methods
    for i, meth in enumerate(methods):
        my = sep_y - 0.1 - i * line_h - 0.13
        ax.text(x - w/2 + 0.15, my, meth, fontsize=6.5, ha='left', va='center',
                color='#555555', fontfamily='DejaVu Sans')

    return {
        'top': (x, y),
        'bottom': (x, y - total_h),
        'left': (x - w/2, y - total_h/2),
        'right': (x + w/2, y - total_h/2),
        'y_bottom': y - total_h,
    }

# Package labels
def draw_package(ax, x, y, w, h, name, color='#2C5F8A'):
    tab_w = len(name) * 0.12 + 0.6
    ax.add_patch(plt.Rectangle((x, y + h), tab_w, 0.35,
                                facecolor=color, edgecolor=color, alpha=0.15, linewidth=1))
    ax.add_patch(plt.Rectangle((x, y), w, h,
                                facecolor=color, edgecolor=color, alpha=0.05, linewidth=1.2,
                                linestyle='--'))
    ax.text(x + tab_w/2, y + h + 0.17, name, fontsize=8, ha='center', va='center',
            fontweight='bold', color=color, fontfamily='DejaVu Sans')

# Package: Models
draw_package(ax, 0.3, 7.5, 10.5, 8.5, 'Models', '#27AE60')

# Package: ViewModels
draw_package(ax, 11.5, 0.3, 12.2, 16.0, 'ViewModels + Services', '#2C5F8A')

# Package: Data
draw_package(ax, 0.3, 0.3, 10.5, 6.5, 'Data + Converters', '#E67E22')

# ============ MODELS ============

role_pts = draw_class(ax, 2.5, 15.5, 'Role', [
    '+ Id : int',
    '+ Name : string',
], [
    '+ Users : ICollection<User>',
], w=3.3, color='#8E44AD')

user_pts = draw_class(ax, 6.5, 15.5, 'User', [
    '+ Id : int',
    '+ Login : string',
    '+ PasswordHash : string',
    '+ FullName : string',
    '+ RoleId : int',
    '+ IsActive : bool',
    '+ LastLoginAt : DateTime?',
], [
    '+ Role : Role',
    '+ Rentals : ICollection<Rental>',
], w=3.8, color='#2C5F8A')

category_pts = draw_class(ax, 2.5, 11.5, 'Category', [
    '+ Id : int',
    '+ Name : string',
], [
    '+ Equipment : ICollection<Equipment>',
    '+ ToString() : string',
], w=3.5, color='#16A085')

equipment_pts = draw_class(ax, 6.8, 11.5, 'Equipment', [
    '+ Id : int',
    '+ Name : string',
    '+ CategoryId : int',
    '+ Description : string?',
    '+ DailyRate : decimal',
    '+ StatusId : int',
], [
    '+ Category : Category',
    '+ Status : EquipmentStatus',
    '+ Rentals : ICollection<Rental>',
], w=3.8, color='#C0392B')

eq_status_pts = draw_class(ax, 2.5, 8.5, 'EquipmentStatus', [
    '+ Id : int',
    '+ Name : string',
], [
    '+ Equipment : ICollection<Equipment>',
], w=3.5, color='#2980B9')

client_pts = draw_class(ax, 3, 5.2, 'Client', [
    '+ Id : int',
    '+ FullName : string',
    '+ Phone : string?',
    '+ Email : string?',
    '+ ClientType : string',
    '+ CompanyName : string?',
], [
    '+ Rentals : ICollection<Rental>',
], w=3.5, color='#27AE60')

rental_pts = draw_class(ax, 7.5, 5.5, 'Rental', [
    '+ Id : int',
    '+ ClientId : int',
    '+ EquipmentId : int',
    '+ StartDate : DateOnly',
    '+ EndDate : DateOnly',
    '+ TotalCost : decimal',
    '+ StatusId : int',
    '+ CreatedBy : int?',
], [
    '+ Client : Client',
    '+ Equipment : Equipment',
    '+ Status : RentalStatus',
], w=3.5, color='#E67E22')

rental_status_pts = draw_class(ax, 3, 1.8, 'RentalStatus', [
    '+ Id : int',
    '+ Name : string',
], [
    '+ Rentals : ICollection<Rental>',
], w=3.5, color='#D35400')

# AppDbContext
dbctx_pts = draw_class(ax, 8, 2, 'AppDbContext', [
    '+ Categories : DbSet',
    '+ Clients : DbSet',
    '+ Equipment : DbSet',
    '+ Rentals : DbSet',
    '+ Users : DbSet',
], [
    '# OnModelCreating()',
], w=3.5, color='#E67E22', stereotype='<< DbContext >>')

# ============ VIEWMODELS ============

base_vm_pts = draw_class(ax, 14, 16, 'BaseViewModel', [
    '+ PropertyChanged : event',
], [
    '# OnPropertyChanged(name)',
    '# SetProperty<T>(ref, val)',
], w=3.8, color='#2C5F8A', stereotype='<< abstract >>')

relay_cmd_pts = draw_class(ax, 19, 16, 'RelayCommand', [
    '- _execute : Action<object?>',
    '- _canExecute : Predicate?',
], [
    '+ Execute(param)',
    '+ CanExecute(param) : bool',
], w=3.8, color='#2C5F8A', stereotype='<< ICommand >>')

login_vm_pts = draw_class(ax, 13, 12.8, 'LoginViewModel', [
    '+ Login : string',
    '+ Password : string',
    '+ ErrorMessage : string',
    '+ IsLoading : bool',
], [
    '+ LoginCommand : ICommand',
    '- ExecuteLoginAsync()',
], w=3.5, color='#E74C3C')

main_vm_pts = draw_class(ax, 17.5, 12.8, 'MainViewModel', [
    '+ CurrentPage : Page',
    '+ CurrentPageName : string',
    '+ ShowReports : bool',
    '+ ShowUsers : bool',
], [
    '+ NavigateCommand : ICommand',
    '+ LogoutCommand : ICommand',
], w=3.5, color='#2C5F8A')

eq_vm_pts = draw_class(ax, 22, 12.8, 'EquipmentViewModel', [
    '+ Equipment : ObservableCollection',
    '+ Categories : ObservableCollection',
    '+ SearchText : string',
    '+ CanAddEdit : bool',
    '+ CanDelete : bool',
], [
    '+ AddCommand : ICommand',
    '+ EditCommand : ICommand',
    '+ DeleteCommand : ICommand',
    '- LoadData()',
    '- ApplyFilter()',
], w=3.5, color='#27AE60')

client_vm_pts = draw_class(ax, 13, 8, 'ClientViewModel', [
    '+ Clients : ObservableCollection',
    '+ SearchText : string',
    '+ CanAddEdit : bool',
    '+ CanDelete : bool',
], [
    '+ AddCommand : ICommand',
    '+ EditCommand : ICommand',
    '+ DeleteCommand : ICommand',
], w=3.5, color='#27AE60')

rental_vm_pts = draw_class(ax, 17.5, 8, 'RentalViewModel', [
    '+ Rentals : ObservableCollection',
    '+ SelectedStatus : RentalStatus',
    '+ DateFrom : DateTime?',
    '+ CanComplete : bool',
], [
    '+ NewRentalCommand : ICommand',
    '+ CompleteCommand : ICommand',
    '+ CancelRentalCommand : ICommand',
    '- ChangeStatus(rental, statusId)',
], w=3.8, color='#E67E22')

reports_vm_pts = draw_class(ax, 22, 8, 'ReportsViewModel', [
    '+ ActiveRentals : ObservableCollection',
    '+ TotalRevenue : decimal',
    '+ RevenueChart : PlotModel',
    '+ Utilization : ObservableCollection',
], [
    '+ RefreshCommand : ICommand',
    '+ CalcRevenueCommand : ICommand',
], w=3.8, color='#9B59B6')

users_vm_pts = draw_class(ax, 15, 3.5, 'UsersViewModel', [
    '+ Users : ObservableCollection',
], [
    '+ AddCommand : ICommand',
    '+ EditCommand : ICommand',
    '+ ToggleBlockCommand : ICommand',
    '+ DeleteCommand : ICommand',
], w=3.5, color='#8E44AD')

app_session_pts = draw_class(ax, 20, 3.5, 'AppSession', [
    '+ CurrentUser : User?',
    '+ CurrentRole : string',
    '+ IsAdmin : bool',
    '+ IsAdminOrManager : bool',
], [
    '+ Login(user, role)',
    '+ Logout()',
], w=3.8, color='#C0392B', stereotype='<< static >>')

# Inheritance arrows (BaseViewModel -> VMs)
def draw_inherit(ax, child_top, parent_bottom, color='#888888'):
    ax.annotate('', xy=(parent_bottom[0], parent_bottom[1]),
                xytext=(child_top[0], child_top[1]),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=1.2,
                               facecolor='white'))

# BaseVM inheritance lines
for vm_pts in [login_vm_pts, main_vm_pts, eq_vm_pts]:
    draw_inherit(ax, vm_pts['top'], base_vm_pts['bottom'])

# Dependency arrows (dashed)
def draw_dependency(ax, from_pt, to_pt, color='#AAAAAA'):
    ax.annotate('', xy=(to_pt[0], to_pt[1]),
                xytext=(from_pt[0], from_pt[1]),
                arrowprops=dict(arrowstyle='->', color=color, lw=1, linestyle='--'))

# Association lines
def draw_assoc(ax, p1, p2, label1='1', label2='*', color='#888888'):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=1, linestyle='-')

# Role -> User
draw_assoc(ax, role_pts['right'], user_pts['left'])
# Category -> Equipment
draw_assoc(ax, category_pts['right'], (equipment_pts['left'][0], equipment_pts['left'][1] + 0.5))
# EquipmentStatus -> Equipment
draw_assoc(ax, eq_status_pts['right'], equipment_pts['left'])
# Client -> Rental
draw_assoc(ax, client_pts['right'], rental_pts['left'])
# RentalStatus -> Rental
draw_assoc(ax, rental_status_pts['right'], (rental_pts['left'][0], rental_pts['left'][1] - 0.5))

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/class_diagram.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: class_diagram.png")
