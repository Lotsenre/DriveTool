import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(1, 1, figsize=(16, 14))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 16)
ax.set_ylim(0, 14)
ax.set_aspect('equal')
ax.axis('off')

# Title
ax.text(8, 13.6, 'Диаграмма последовательности', fontsize=16, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(8, 13.2, 'Сценарий: Оформление новой аренды', fontsize=11, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

# Participants
participants = [
    ('Пользователь', 2, '#E74C3C'),
    ('RentalsPage', 5, '#3498DB'),
    ('RentalViewModel', 8, '#2ECC71'),
    ('RentalDialog', 11, '#9B59B6'),
    ('AppDbContext', 14, '#E67E22'),
]

for name, x, color in participants:
    box = FancyBboxPatch((x - 1.1, 12.3), 2.2, 0.7, boxstyle="round,pad=0.05",
                          facecolor=color, edgecolor=color, alpha=0.15, linewidth=1.5)
    ax.add_patch(box)
    ax.add_patch(FancyBboxPatch((x - 1.1, 12.3), 2.2, 0.7, boxstyle="round,pad=0.05",
                                 facecolor='none', edgecolor=color, linewidth=1.5))
    ax.text(x, 12.65, name, fontsize=9, ha='center', va='center', fontweight='bold',
            color=color, fontfamily='DejaVu Sans')
    # Lifeline
    ax.plot([x, x], [12.3, 0.5], color='#BBBBBB', linewidth=0.8, linestyle='--')

# Activation bars
def activation(ax, x, y_top, y_bottom, color):
    rect = mpatches.Rectangle((x - 0.12, y_bottom), 0.24, y_top - y_bottom,
                               facecolor=color, edgecolor=color, alpha=0.2, linewidth=1)
    ax.add_patch(rect)

# Messages
def msg(ax, x1, x2, y, text, style='solid', color='#333333', response=False):
    ls = '--' if style == 'dashed' else '-'
    head = '<-' if response else '->'
    hw = 0.15
    hl = 0.2
    dx = x2 - x1
    if response:
        ax.annotate('', xy=(x1, y), xytext=(x2, y),
                    arrowprops=dict(arrowstyle='->', color=color, lw=1.2, linestyle=ls))
    else:
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle='->', color=color, lw=1.2, linestyle=ls))
    tx = (x1 + x2) / 2
    ax.text(tx, y + 0.15, text, fontsize=7.5, ha='center', va='bottom', color=color,
            fontfamily='DejaVu Sans')

y = 11.8
step = 0.85

# Activation bars for participants
activation(ax, 2, 12.0, 1.0, '#E74C3C')
activation(ax, 5, 11.9, 1.5, '#3498DB')
activation(ax, 8, 11.5, 1.8, '#2ECC71')
activation(ax, 11, 10.3, 4.5, '#9B59B6')
activation(ax, 14, 7.2, 3.5, '#E67E22')

# 1. User clicks "New Rental"
msg(ax, 2, 5, y, '1. Нажатие "НОВАЯ АРЕНДА"')
y -= step

# 2. Page invokes command
msg(ax, 5, 8, y, '2. NewRentalCommand.Execute()')
y -= step

# 3. VM creates dialog
msg(ax, 8, 11, y, '3. new RentalDialog()')
y -= step

# 4. Dialog loads clients
msg(ax, 11, 14, y, '4. LoadClients() + LoadEquipment(status=1)')
y -= step

# 5. DB returns data
msg(ax, 14, 11, y, '5. List<Client>, List<Equipment>', style='dashed', response=True)
y -= step

# 6. User selects client + equipment + dates
msg(ax, 2, 11, y, '6. Выбор клиента, техники, дат')
y -= step

# 7. Auto-calc cost
ax.text(12.3, y + 0.1, 'total = daily_rate *\n(end - start).Days', fontsize=7,
        ha='center', va='center', fontfamily='DejaVu Sans',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#FFF9C4', edgecolor='#F9A825', linewidth=0.8))
y -= step

# 8. User confirms
msg(ax, 2, 11, y, '7. Нажатие "СОХРАНИТЬ"')
y -= step

# 9. Dialog returns rental
msg(ax, 11, 8, y, '8. ResultRental (Client, Equipment, Dates, Cost)', style='dashed', response=True)
y -= step

# 10. VM sets CreatedBy + saves
msg(ax, 8, 14, y, '9. rental.CreatedBy = CurrentUser.Id')
y -= step

# 11. Update equipment status
msg(ax, 8, 14, y, '10. equipment.StatusId = 2 ("В аренде")')
y -= step

# 12. SaveChangesAsync
msg(ax, 14, 8, y, '11. SaveChangesAsync() -> OK', style='dashed', response=True)
y -= step

# 13. Refresh list
msg(ax, 8, 5, y, '12. LoadData() -> обновление таблицы', style='dashed', response=True)

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/sequence_auth.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: sequence_auth.png")
