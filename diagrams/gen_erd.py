import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(1, 1, figsize=(22, 16))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 22)
ax.set_ylim(0, 16)
ax.set_aspect('equal')
ax.axis('off')

ax.text(11, 15.5, 'ER-диаграмма базы данных', fontsize=18, fontweight='bold',
        ha='center', va='center', fontfamily='DejaVu Sans')
ax.text(11, 15.1, 'PostgreSQL 16 | Третья нормальная форма (3НФ)', fontsize=11, ha='center',
        va='center', color='#555555', fontfamily='DejaVu Sans')

def draw_table(ax, x, y, name, fields, w=4.2, color='#2C5F8A'):
    row_h = 0.32
    header_h = 0.5
    total_h = header_h + len(fields) * row_h + 0.1

    # Shadow
    shadow = FancyBboxPatch((x - w/2 + 0.05, y - total_h + 0.05 - 0.05), w, total_h,
                             boxstyle="round,pad=0.08", facecolor='#E0E0E0', edgecolor='none')
    ax.add_patch(shadow)

    # Body
    body = FancyBboxPatch((x - w/2, y - total_h + 0.05), w, total_h,
                           boxstyle="round,pad=0.08", facecolor='white', edgecolor=color, linewidth=1.5)
    ax.add_patch(body)

    # Header
    header = FancyBboxPatch((x - w/2, y - header_h + 0.05), w, header_h,
                             boxstyle="round,pad=0.08", facecolor=color, edgecolor=color, linewidth=1.5)
    ax.add_patch(header)
    # Cover bottom corners of header
    ax.add_patch(plt.Rectangle((x - w/2, y - header_h + 0.05), w, header_h * 0.4,
                                facecolor=color, edgecolor='none'))

    ax.text(x, y - header_h/2 + 0.15, name, fontsize=10, ha='center', va='center',
            fontweight='bold', color='white', fontfamily='DejaVu Sans')

    # Fields
    for i, (fname, ftype, fkey) in enumerate(fields):
        fy = y - header_h - i * row_h - 0.15
        prefix = ''
        fcolor = '#333333'
        if fkey == 'PK':
            prefix = 'PK  '
            fcolor = '#C0392B'
        elif fkey == 'FK':
            prefix = 'FK  '
            fcolor = '#2980B9'

        ax.text(x - w/2 + 0.2, fy, prefix + fname, fontsize=7.5, ha='left', va='center',
                fontweight='bold' if fkey else 'normal', color=fcolor, fontfamily='DejaVu Sans')
        ax.text(x + w/2 - 0.2, fy, ftype, fontsize=7, ha='right', va='center',
                color='#888888', fontfamily='DejaVu Sans')

        if i < len(fields) - 1:
            ax.plot([x - w/2 + 0.1, x + w/2 - 0.1], [fy - row_h/2, fy - row_h/2],
                    color='#EEEEEE', linewidth=0.5)

    # Return connection points
    return {
        'top': (x, y + 0.05),
        'bottom': (x, y - total_h + 0.05),
        'left': (x - w/2, y - total_h/2 + 0.05),
        'right': (x + w/2, y - total_h/2 + 0.05),
    }

# Tables
roles_pts = draw_table(ax, 3, 14, 'roles', [
    ('id', 'SERIAL', 'PK'),
    ('name', 'VARCHAR(50)', ''),
], w=3.5, color='#8E44AD')

users_pts = draw_table(ax, 8, 14, 'users', [
    ('id', 'SERIAL', 'PK'),
    ('login', 'VARCHAR(100)', ''),
    ('password_hash', 'VARCHAR(255)', ''),
    ('full_name', 'VARCHAR(200)', ''),
    ('role_id', 'INT', 'FK'),
    ('is_active', 'BOOLEAN', ''),
    ('last_login_at', 'TIMESTAMP', ''),
    ('created_at', 'TIMESTAMP', ''),
], w=4.5, color='#2C5F8A')

clients_pts = draw_table(ax, 3, 9, 'clients', [
    ('id', 'SERIAL', 'PK'),
    ('full_name', 'VARCHAR(200)', ''),
    ('phone', 'VARCHAR(20)', ''),
    ('email', 'VARCHAR(150)', ''),
    ('passport_data', 'VARCHAR(100)', ''),
    ('client_type', 'VARCHAR(20)', ''),
    ('company_name', 'VARCHAR(200)', ''),
    ('created_at', 'TIMESTAMP', ''),
], w=4.2, color='#27AE60')

rentals_pts = draw_table(ax, 10, 8.5, 'rentals', [
    ('id', 'SERIAL', 'PK'),
    ('client_id', 'INT', 'FK'),
    ('equipment_id', 'INT', 'FK'),
    ('start_date', 'DATE', ''),
    ('end_date', 'DATE', ''),
    ('total_cost', 'NUMERIC(12,2)', ''),
    ('status_id', 'INT', 'FK'),
    ('created_by', 'INT', 'FK'),
    ('created_at', 'TIMESTAMP', ''),
], w=4.5, color='#E67E22')

equipment_pts = draw_table(ax, 17.5, 10, 'equipment', [
    ('id', 'SERIAL', 'PK'),
    ('name', 'VARCHAR(200)', ''),
    ('category_id', 'INT', 'FK'),
    ('description', 'TEXT', ''),
    ('daily_rate', 'NUMERIC(10,2)', ''),
    ('status_id', 'INT', 'FK'),
    ('created_at', 'TIMESTAMP', ''),
], w=4.2, color='#C0392B')

categories_pts = draw_table(ax, 17.5, 14.5, 'categories', [
    ('id', 'SERIAL', 'PK'),
    ('name', 'VARCHAR(100)', ''),
], w=3.5, color='#16A085')

eq_statuses_pts = draw_table(ax, 17.5, 5.5, 'equipment_statuses', [
    ('id', 'SERIAL', 'PK'),
    ('name', 'VARCHAR(50)', ''),
], w=3.8, color='#2980B9')

rental_statuses_pts = draw_table(ax, 10, 3.5, 'rental_statuses', [
    ('id', 'SERIAL', 'PK'),
    ('name', 'VARCHAR(50)', ''),
], w=3.8, color='#D35400')

# Relationships with multiplicity labels
def draw_relation(ax, p1, p2, label1='1', label2='*', color='#888888', style='-'):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=1.5, linestyle=style)
    # Label near p1
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    d = (dx**2 + dy**2)**0.5
    if d > 0:
        ox, oy = -dy/d * 0.2, dx/d * 0.2
        ax.text(p1[0] + dx*0.08 + ox, p1[1] + dy*0.08 + oy, label1,
                fontsize=9, ha='center', va='center', fontweight='bold', color='#C0392B',
                fontfamily='DejaVu Sans')
        ax.text(p2[0] - dx*0.08 + ox, p2[1] - dy*0.08 + oy, label2,
                fontsize=9, ha='center', va='center', fontweight='bold', color='#C0392B',
                fontfamily='DejaVu Sans')

# roles -> users (1:N)
draw_relation(ax, roles_pts['right'], users_pts['left'])

# users -> rentals (1:N) via created_by
draw_relation(ax, (users_pts['bottom'][0], users_pts['bottom'][1]),
              (rentals_pts['top'][0], rentals_pts['top'][1]))

# clients -> rentals (1:N)
draw_relation(ax, clients_pts['right'],
              (rentals_pts['left'][0], rentals_pts['left'][1] + 0.3))

# equipment -> rentals (1:N)
draw_relation(ax, equipment_pts['left'],
              (rentals_pts['right'][0], rentals_pts['right'][1] + 0.3))

# categories -> equipment (1:N)
draw_relation(ax, categories_pts['bottom'], equipment_pts['top'])

# equipment_statuses -> equipment (1:N)
draw_relation(ax, eq_statuses_pts['top'], equipment_pts['bottom'])

# rental_statuses -> rentals (1:N)
draw_relation(ax, rental_statuses_pts['top'], rentals_pts['bottom'])

# Indexes annotation
ax.text(11, 1.5, 'Индексы: idx_rentals_client, idx_rentals_equipment, idx_rentals_status,\n'
        'idx_rentals_dates, idx_equipment_category, idx_equipment_status',
        fontsize=8, ha='center', va='center', color='#888888', fontfamily='DejaVu Sans',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#F5F5F5', edgecolor='#DDDDDD'))

# Legend
ax.text(1, 1.5, 'PK - Primary Key\nFK - Foreign Key\n1 / * - Кардинальность (один-ко-многим)',
        fontsize=8, ha='left', va='center', color='#666666', fontfamily='DejaVu Sans',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#FAFAFA', edgecolor='#DDDDDD'))

plt.tight_layout()
plt.savefig('C:/Users/Ernesto/Desktop/Ананас/diagrams/erd.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("Done: erd.png")
