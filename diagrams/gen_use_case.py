import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

fig, ax = plt.subplots(1, 1, figsize=(18, 14))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 18)
ax.set_ylim(0, 14)
ax.set_aspect('equal')
ax.axis('off')

# Title
ax.text(9, 13.5, 'Диаграмма вариантов использования', fontsize=16, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(9, 13.1, 'Информационная система ToolDrive', fontsize=11, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

# System boundary
system_rect = FancyBboxPatch((4.5, 0.3), 9.5, 12.5, boxstyle="round,pad=0.3",
                              facecolor='#F0F8FF', edgecolor='#2C5F8A', linewidth=2)
ax.add_patch(system_rect)
ax.text(9.25, 12.5, '<< system >>', fontsize=9, ha='center', va='center',
        color='#2C5F8A', fontstyle='italic', fontfamily='DejaVu Sans')
ax.text(9.25, 12.1, 'ToolDrive', fontsize=12, ha='center', va='center',
        fontweight='bold', color='#2C5F8A', fontfamily='DejaVu Sans')

def draw_actor(ax, x, y, name, color='#333333'):
    head = plt.Circle((x, y + 0.35), 0.15, fill=False, edgecolor=color, linewidth=1.5)
    ax.add_patch(head)
    ax.plot([x, x], [y + 0.2, y - 0.15], color=color, linewidth=1.5)
    ax.plot([x - 0.25, x + 0.25], [y + 0.1, y + 0.1], color=color, linewidth=1.5)
    ax.plot([x, x - 0.2], [y - 0.15, y - 0.5], color=color, linewidth=1.5)
    ax.plot([x, x + 0.2], [y - 0.15, y - 0.5], color=color, linewidth=1.5)
    ax.text(x, y - 0.7, name, fontsize=9, ha='center', va='top', fontweight='bold',
            color=color, fontfamily='DejaVu Sans')

def draw_usecase(ax, x, y, text, color='#2C5F8A'):
    ellipse = mpatches.Ellipse((x, y), 3.2, 0.65, facecolor='white',
                                edgecolor=color, linewidth=1.3)
    ax.add_patch(ellipse)
    ax.text(x, y, text, fontsize=8, ha='center', va='center', fontfamily='DejaVu Sans')

# Actors
draw_actor(ax, 1.5, 9.5, 'Администратор', '#C0392B')
draw_actor(ax, 1.5, 5.5, 'Менеджер', '#2980B9')
draw_actor(ax, 1.5, 1.5, 'Оператор', '#27AE60')

# Use cases - positioned in system boundary
# Shared (all roles) - right side
uc_positions = {
    'Авторизация': (7, 11.3),
    'Просмотр каталога техники': (7, 10.4),
    'Просмотр клиентов': (7, 9.5),
    'Просмотр аренд': (7, 8.6),
    'Создание аренды': (7, 7.7),
    'Смена пароля': (7, 6.8),
    # Manager + Admin
    'Добавление/редактирование техники': (11, 10.4),
    'Добавление/редактирование клиентов': (11, 9.5),
    'Завершение/отмена аренды': (11, 8.6),
    'Просмотр отчетов': (11, 7.7),
    # Admin only
    'Удаление техники/клиентов': (11, 5.5),
    'Управление пользователями': (11, 4.6),
    'Блокировка пользователей': (11, 3.7),
    'Регистрация': (7, 5.9),
    'Назначение ролей': (11, 2.8),
}

for name, (x, y) in uc_positions.items():
    draw_usecase(ax, x, y, name)

# Association lines - Admin (red actor at y=9.5)
admin_ucs = ['Авторизация', 'Просмотр каталога техники', 'Просмотр клиентов',
             'Просмотр аренд', 'Создание аренды', 'Смена пароля',
             'Добавление/редактирование техники', 'Добавление/редактирование клиентов',
             'Завершение/отмена аренды', 'Просмотр отчетов',
             'Удаление техники/клиентов', 'Управление пользователями',
             'Блокировка пользователей', 'Назначение ролей']

manager_ucs = ['Авторизация', 'Просмотр каталога техники', 'Просмотр клиентов',
               'Просмотр аренд', 'Создание аренды', 'Смена пароля',
               'Добавление/редактирование техники', 'Добавление/редактирование клиентов',
               'Завершение/отмена аренды', 'Просмотр отчетов']

operator_ucs = ['Авторизация', 'Просмотр каталога техники', 'Просмотр клиентов',
                'Просмотр аренд', 'Создание аренды', 'Смена пароля', 'Регистрация']

def draw_assoc(ax, actor_x, actor_y, uc_name, color, alpha=0.3):
    ux, uy = uc_positions[uc_name]
    ax.plot([actor_x + 0.3, ux - 1.6], [actor_y, uy], color=color, linewidth=0.8, alpha=alpha)

for uc in admin_ucs:
    draw_assoc(ax, 1.5, 9.5, uc, '#C0392B', 0.35)
for uc in manager_ucs:
    draw_assoc(ax, 1.5, 5.5, uc, '#2980B9', 0.35)
for uc in operator_ucs:
    draw_assoc(ax, 1.5, 1.5, uc, '#27AE60', 0.35)

# Legend
legend_y = 1.2
ax.add_patch(FancyBboxPatch((5, 0.5), 8.5, 1.0, boxstyle="round,pad=0.1",
             facecolor='#FAFAFA', edgecolor='#CCCCCC', linewidth=0.8))
ax.plot([5.3, 6.0], [1.1, 1.1], color='#C0392B', linewidth=1.5)
ax.text(6.2, 1.1, 'Администратор', fontsize=8, va='center', color='#C0392B', fontfamily='DejaVu Sans')
ax.plot([7.8, 8.5], [1.1, 1.1], color='#2980B9', linewidth=1.5)
ax.text(8.7, 1.1, 'Менеджер', fontsize=8, va='center', color='#2980B9', fontfamily='DejaVu Sans')
ax.plot([10.0, 10.7], [1.1, 1.1], color='#27AE60', linewidth=1.5)
ax.text(10.9, 1.1, 'Оператор', fontsize=8, va='center', color='#27AE60', fontfamily='DejaVu Sans')

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/use_case.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: use_case.png")
