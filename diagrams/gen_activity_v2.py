# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(1, 1, figsize=(14, 24))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 14)
ax.set_ylim(0, 24)
ax.set_aspect('equal')
ax.axis('off')

# Title
ax.text(5.5, 23.5, 'Диаграмма деятельности', fontsize=18, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(5.5, 23.0, 'Процесс: Авторизация пользователя', fontsize=12, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

# Colors
C_ACTION = '#1B4F72'
C_DECISION = '#D4AC0D'
C_ERROR = '#C0392B'
C_ARROW = '#444444'
C_LABEL = '#7D3C98'

def draw_start(ax, x, y):
    ax.add_patch(plt.Circle((x, y), 0.22, facecolor='#2C3E50', edgecolor='#2C3E50', linewidth=2, zorder=5))

def draw_end(ax, x, y):
    ax.add_patch(plt.Circle((x, y), 0.28, facecolor='white', edgecolor='#2C3E50', linewidth=2.5, zorder=5))
    ax.add_patch(plt.Circle((x, y), 0.17, facecolor='#2C3E50', edgecolor='#2C3E50', linewidth=1, zorder=6))

def draw_action(ax, x, y, text, w=4.2, h=0.8, color=C_ACTION):
    box = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.18",
                          facecolor=color, edgecolor=color, alpha=0.12, linewidth=2, zorder=3)
    ax.add_patch(box)
    border = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.18",
                             facecolor='none', edgecolor=color, linewidth=2, zorder=4)
    ax.add_patch(border)
    ax.text(x, y, text, fontsize=10, ha='center', va='center', fontweight='bold',
            color=color, fontfamily='DejaVu Sans', zorder=5)

def draw_error(ax, x, y, line1, line2, w=3.2, h=0.8):
    box = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.15",
                          facecolor=C_ERROR, edgecolor=C_ERROR, alpha=0.10, linewidth=1.8, zorder=3)
    ax.add_patch(box)
    border = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.15",
                             facecolor='none', edgecolor=C_ERROR, linewidth=1.8, zorder=4)
    ax.add_patch(border)
    ax.text(x, y + 0.13, line1, fontsize=9, ha='center', va='center',
            fontweight='bold', color=C_ERROR, fontfamily='DejaVu Sans', zorder=5)
    ax.text(x, y - 0.13, line2, fontsize=9, ha='center', va='center',
            color=C_ERROR, fontfamily='DejaVu Sans', zorder=5)

def draw_diamond(ax, x, y, size=0.42):
    diamond = mpatches.RegularPolygon((x, y), 4, radius=size, orientation=0,
                                       facecolor='#FEF9E7', edgecolor=C_DECISION, linewidth=2, zorder=4)
    ax.add_patch(diamond)

def arrow_v(ax, x, y1, y2, label=None, label_x_off=-0.35):
    ax.annotate('', xy=(x, y2), xytext=(x, y1),
                arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.8), zorder=2)
    if label:
        ax.text(x + label_x_off, (y1 + y2) / 2, label, fontsize=9, ha='right', va='center',
                color=C_LABEL, fontweight='bold', fontfamily='DejaVu Sans', zorder=5)

def arrow_h(ax, x1, x2, y, label=None):
    ax.annotate('', xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.8), zorder=2)
    if label:
        ax.text((x1 + x2) / 2, y + 0.22, label, fontsize=9, ha='center', va='bottom',
                color=C_LABEL, fontweight='bold', fontfamily='DejaVu Sans', zorder=5)

# Layout: Main flow at x=5.5, errors at x=11, merge rail at x=8
MX = 5.5
EX = 11.0
RAIL_X = 8.2  # vertical merge rail

# ============ MAIN FLOW ============

# Start
y = 22.2
draw_start(ax, MX, y)
arrow_v(ax, MX, y - 0.22, y - 0.8)

# A1: Open login window
y = 21.0
draw_action(ax, MX, y, 'Открытие окна авторизации')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# A2: Enter credentials
y = 19.5
draw_action(ax, MX, y, 'Ввод логина и пароля')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# A3: Click login button
y = 18.0
draw_action(ax, MX, y, 'Нажатие кнопки "ВОЙТИ"')
arrow_v(ax, MX, y - 0.4, y - 1.0)

# D1: Fields filled?
y_d1 = 16.5
draw_diamond(ax, MX, y_d1)
ax.text(MX, y_d1, '?', fontsize=11, ha='center', va='center', fontweight='bold',
        color=C_DECISION, zorder=6)
ax.text(MX + 0.55, y_d1 + 0.5, 'Поля заполнены?', fontsize=9.5, ha='left', va='center',
        color='#555', fontfamily='DejaVu Sans', fontstyle='italic')

# D1 [No] -> right -> error
arrow_h(ax, MX + 0.42, EX - 1.6, y_d1, '[Нет]')
draw_error(ax, EX, y_d1, 'Ошибка:', '"Заполните все поля"')

# D1 [Yes] -> down
arrow_v(ax, MX, y_d1 - 0.42, y_d1 - 1.3, '[Да]')

# A4: Search user
y = 14.7
draw_action(ax, MX, y, 'Поиск пользователя в БД')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# D2: User found?
y_d2 = 13.1
draw_diamond(ax, MX, y_d2)
ax.text(MX, y_d2, '?', fontsize=11, ha='center', va='center', fontweight='bold',
        color=C_DECISION, zorder=6)
ax.text(MX + 0.55, y_d2 + 0.5, 'Пользователь найден?', fontsize=9.5, ha='left', va='center',
        color='#555', fontfamily='DejaVu Sans', fontstyle='italic')

arrow_h(ax, MX + 0.42, EX - 1.6, y_d2, '[Нет]')
draw_error(ax, EX, y_d2, 'Ошибка:', '"Неверный логин"')

arrow_v(ax, MX, y_d2 - 0.42, y_d2 - 1.3, '[Да]')

# D3: Account active?
y_d3 = 11.3
draw_diamond(ax, MX, y_d3)
ax.text(MX, y_d3, '?', fontsize=11, ha='center', va='center', fontweight='bold',
        color=C_DECISION, zorder=6)
ax.text(MX + 0.55, y_d3 + 0.5, 'Аккаунт активен?', fontsize=9.5, ha='left', va='center',
        color='#555', fontfamily='DejaVu Sans', fontstyle='italic')

arrow_h(ax, MX + 0.42, EX - 1.6, y_d3, '[Нет]')
draw_error(ax, EX, y_d3, 'Ошибка:', '"Аккаунт заблокирован"')

arrow_v(ax, MX, y_d3 - 0.42, y_d3 - 1.3, '[Да]')

# A5: BCrypt verify
y = 9.5
draw_action(ax, MX, y, 'Проверка пароля: BCrypt.Verify()')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# D4: Password correct?
y_d4 = 7.9
draw_diamond(ax, MX, y_d4)
ax.text(MX, y_d4, '?', fontsize=11, ha='center', va='center', fontweight='bold',
        color=C_DECISION, zorder=6)
ax.text(MX + 0.55, y_d4 + 0.5, 'Пароль верный?', fontsize=9.5, ha='left', va='center',
        color='#555', fontfamily='DejaVu Sans', fontstyle='italic')

arrow_h(ax, MX + 0.42, EX - 1.6, y_d4, '[Нет]')
draw_error(ax, EX, y_d4, 'Ошибка:', '"Неверный пароль"')

arrow_v(ax, MX, y_d4 - 0.42, y_d4 - 1.3, '[Да]')

# ============ RETURN ARROWS (merge rail pattern) ============
# All errors -> vertical rail at RAIL_X going UP -> back to "Ввод логина и пароля"

# Draw vertical merge rail
rail_top = 19.5  # y of "Ввод логина и пароля"
rail_bottom = y_d4 - 0.2

# Horizontal lines from each error to the rail
for y_err in [y_d1, y_d2, y_d3, y_d4]:
    # Error box right edge to rail
    ax.plot([EX + 1.6, EX + 2.0], [y_err, y_err], color='#AAAAAA', linewidth=1.2, zorder=1)
    ax.plot([EX + 2.0, EX + 2.0], [y_err, y_err - 0.4], color='#AAAAAA', linewidth=1.2, zorder=1)

# Single vertical rail line
ax.plot([EX + 2.0, EX + 2.0], [y_d1 - 0.4, y_d4 - 0.4], color='#AAAAAA', linewidth=1.2, linestyle='-', zorder=1)

# From bottom of rail, go left then up to merge back
ax.plot([EX + 2.0, EX + 2.5], [y_d4 - 0.4, y_d4 - 0.4], color='#AAAAAA', linewidth=1.2, zorder=1)
ax.plot([EX + 2.5, EX + 2.5], [y_d4 - 0.4, rail_top + 1.5], color='#AAAAAA', linewidth=1.2, zorder=1)
ax.plot([EX + 2.5, MX + 0.2], [rail_top + 1.5, rail_top + 1.5], color='#AAAAAA', linewidth=1.2, zorder=1)
ax.annotate('', xy=(MX + 0.2, rail_top + 0.4), xytext=(MX + 0.2, rail_top + 1.5),
            arrowprops=dict(arrowstyle='->', color='#AAAAAA', lw=1.2), zorder=1)

# Small label on merge
ax.text(EX + 2.7, (y_d1 + y_d4) / 2, 'Повтор\nввода', fontsize=7, ha='left', va='center',
        color='#999999', fontfamily='DejaVu Sans', fontstyle='italic', zorder=1)

# ============ SUCCESS PATH (continues down) ============

# A6: Create session
y = 6.2
draw_action(ax, MX, y, 'AppSession.Login(user, role)')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# A7: Update last login
y = 4.7
draw_action(ax, MX, y, 'Обновление LastLoginAt в БД')
arrow_v(ax, MX, y - 0.4, y - 1.1)

# A8: Open main window
y = 3.2
draw_action(ax, MX, y, 'Открытие главного окна')
ax.text(MX, y - 0.55, '(навигация в зависимости от роли)', fontsize=8, ha='center', va='center',
        color='#777', fontfamily='DejaVu Sans', fontstyle='italic')
arrow_v(ax, MX, y - 0.75, y - 1.4)

# A9: Close login
y = 1.4
draw_action(ax, MX, y, 'Закрытие окна авторизации')
arrow_v(ax, MX, y - 0.4, y - 1.0)

# End
draw_end(ax, MX, 0.15)

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/activity_auth.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: activity_auth.png")
