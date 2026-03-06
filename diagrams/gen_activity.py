import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(1, 1, figsize=(12, 18))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 12)
ax.set_ylim(0, 18)
ax.set_aspect('equal')
ax.axis('off')

ax.text(5, 17.5, 'Диаграмма деятельности', fontsize=16, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(5, 17.1, 'Процесс: Авторизация пользователя', fontsize=11, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

C_ACTION = '#2C5F8A'
C_DECISION = '#E67E22'
C_ARROW = '#555555'

def draw_start(ax, x, y):
    ax.add_patch(plt.Circle((x, y), 0.2, facecolor='#333', edgecolor='#333', linewidth=2))

def draw_end(ax, x, y):
    ax.add_patch(plt.Circle((x, y), 0.25, facecolor='white', edgecolor='#333', linewidth=2))
    ax.add_patch(plt.Circle((x, y), 0.15, facecolor='#333', edgecolor='#333', linewidth=1))

def draw_action(ax, x, y, text, w=3.5, h=0.7, color=C_ACTION):
    box = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.15",
                          facecolor=color, edgecolor=color, alpha=0.12, linewidth=1.5)
    ax.add_patch(box)
    border = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.15",
                             facecolor='none', edgecolor=color, linewidth=1.5)
    ax.add_patch(border)
    ax.text(x, y, text, fontsize=9, ha='center', va='center', fontweight='bold',
            color=color, fontfamily='DejaVu Sans')

def draw_diamond(ax, x, y, label):
    diamond = mpatches.RegularPolygon((x, y), 4, radius=0.35, orientation=0,
                                       facecolor='#FFF9C4', edgecolor=C_DECISION, linewidth=1.5)
    ax.add_patch(diamond)
    ax.text(x, y, '?', fontsize=10, ha='center', va='center', fontweight='bold', color=C_DECISION)
    ax.text(x - 0.5, y + 0.38, label, fontsize=8, ha='center', va='bottom',
            color='#555', fontfamily='DejaVu Sans')

def arrow_down(ax, x, y1, y2, label=None):
    ax.annotate('', xy=(x, y2), xytext=(x, y1),
                arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.5))
    if label:
        ax.text(x - 0.3, (y1 + y2) / 2, label, fontsize=8, ha='right', va='center',
                color=C_DECISION, fontweight='bold', fontfamily='DejaVu Sans')

def arrow_right(ax, x1, x2, y, label=None):
    ax.annotate('', xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.5))
    if label:
        ax.text((x1 + x2) / 2, y + 0.2, label, fontsize=8, ha='center', va='bottom',
                color=C_DECISION, fontweight='bold', fontfamily='DejaVu Sans')

MX = 5  # Main flow X
RX = 9  # Right branch X

# Start
draw_start(ax, MX, 16.5)
arrow_down(ax, MX, 16.3, 15.8)

# Actions and decisions
draw_action(ax, MX, 15.5, 'Открытие окна авторизации')
arrow_down(ax, MX, 15.15, 14.6)

draw_action(ax, MX, 14.3, 'Ввод логина и пароля')
arrow_down(ax, MX, 13.95, 13.4)

draw_action(ax, MX, 13.1, 'Нажатие кнопки "ВОЙТИ"')
arrow_down(ax, MX, 12.75, 12.2)

# Decision 1
draw_diamond(ax, MX, 12.0, 'Поля заполнены?')
arrow_right(ax, MX + 0.35, RX - 1.4, 12.0, '[Нет]')
draw_action(ax, RX, 12.0, 'Ошибка:\n"Заполните все поля"', w=2.8, h=0.7, color='#E74C3C')
# Return arrow
ax.plot([RX, RX], [11.65, 11.2], color=C_ARROW, linewidth=1.2)
ax.plot([RX, MX + 1.75], [11.2, 11.2], color=C_ARROW, linewidth=1.2)
ax.annotate('', xy=(MX + 1.75, 14.3), xytext=(MX + 1.75, 11.2),
            arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.2))

arrow_down(ax, MX, 11.65, 11.1, '[Да]')

# Action: Search user
draw_action(ax, MX, 10.8, 'Поиск пользователя в БД по логину')
arrow_down(ax, MX, 10.45, 9.9)

# Decision 2
draw_diamond(ax, MX, 9.7, 'Пользователь найден?')
arrow_right(ax, MX + 0.35, RX - 1.4, 9.7, '[Нет]')
draw_action(ax, RX, 9.7, 'Ошибка:\n"Неверный логин"', w=2.8, h=0.7, color='#E74C3C')
ax.plot([RX, RX], [9.35, 8.9], color=C_ARROW, linewidth=1.2)
ax.plot([RX, MX + 1.75], [8.9, 8.9], color=C_ARROW, linewidth=1.2)
ax.annotate('', xy=(MX + 1.75, 14.3), xytext=(MX + 1.75, 8.9),
            arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.2))

arrow_down(ax, MX, 9.35, 8.8, '[Да]')

# Decision 3
draw_diamond(ax, MX, 8.6, 'Аккаунт активен?')
arrow_right(ax, MX + 0.35, RX - 1.4, 8.6, '[Нет]')
draw_action(ax, RX, 8.6, 'Ошибка:\n"Аккаунт заблокирован"', w=2.8, h=0.7, color='#E74C3C')
ax.plot([RX, RX], [8.25, 7.8], color=C_ARROW, linewidth=1.2)
ax.plot([RX, MX + 1.75], [7.8, 7.8], color=C_ARROW, linewidth=1.2)
ax.annotate('', xy=(MX + 1.75, 14.3), xytext=(MX + 1.75, 7.8),
            arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.2))

arrow_down(ax, MX, 8.25, 7.7, '[Да]')

# BCrypt verify
draw_action(ax, MX, 7.4, 'Проверка пароля: BCrypt.Verify()')
arrow_down(ax, MX, 7.05, 6.5)

# Decision 4
draw_diamond(ax, MX, 6.3, 'Пароль верный?')
arrow_right(ax, MX + 0.35, RX - 1.4, 6.3, '[Нет]')
draw_action(ax, RX, 6.3, 'Ошибка:\n"Неверный пароль"', w=2.8, h=0.7, color='#E74C3C')
ax.plot([RX, RX], [5.95, 5.5], color=C_ARROW, linewidth=1.2)
ax.plot([RX, MX + 1.75], [5.5, 5.5], color=C_ARROW, linewidth=1.2)
ax.annotate('', xy=(MX + 1.75, 14.3), xytext=(MX + 1.75, 5.5),
            arrowprops=dict(arrowstyle='->', color=C_ARROW, lw=1.2))

arrow_down(ax, MX, 5.95, 5.4, '[Да]')

# Final actions
draw_action(ax, MX, 5.1, 'AppSession.Login(user, role)')
arrow_down(ax, MX, 4.75, 4.2)

draw_action(ax, MX, 3.9, 'Обновление LastLoginAt в БД')
arrow_down(ax, MX, 3.55, 3.0)

draw_action(ax, MX, 2.7, 'Открытие главного окна (навигация по роли)')
arrow_down(ax, MX, 2.35, 1.8)

draw_action(ax, MX, 1.5, 'Закрытие окна авторизации')
arrow_down(ax, MX, 1.15, 0.6)

draw_end(ax, MX, 0.4)

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/activity_auth.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: activity_auth.png")
