using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;

namespace ToolDrive.Views.Dialogs;

public partial class EquipmentDialog : Window
{
    public Equipment? ResultEquipment { get; private set; }
    private readonly Equipment? _existing;

    public EquipmentDialog(Equipment? existing = null)
    {
        InitializeComponent();
        _existing = existing;
        LoadData();
    }

    private async void LoadData()
    {
        using var db = App.CreateDbContext();
        var categories = await db.Categories.OrderBy(c => c.Name).ToListAsync();
        var statuses = await db.EquipmentStatuses.OrderBy(s => s.Name).ToListAsync();

        CategoryBox.ItemsSource = categories;
        StatusBox.ItemsSource = statuses;

        if (_existing != null)
        {
            NameBox.Text = _existing.Name;
            CategoryBox.SelectedItem = categories.FirstOrDefault(c => c.Id == _existing.CategoryId);
            DescriptionBox.Text = _existing.Description;
            RateBox.Text = _existing.DailyRate.ToString("F2");
            StatusBox.SelectedItem = statuses.FirstOrDefault(s => s.Id == _existing.StatusId);
        }
        else
        {
            StatusBox.SelectedIndex = 0;
        }
    }

    private void Save_Click(object sender, RoutedEventArgs e)
    {
        if (string.IsNullOrWhiteSpace(NameBox.Text))
        {
            MessageBox.Show("Введите название.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (CategoryBox.SelectedItem is not Category cat)
        {
            MessageBox.Show("Выберите категорию.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (!decimal.TryParse(RateBox.Text.Replace(',', '.'),
                System.Globalization.NumberStyles.Any,
                System.Globalization.CultureInfo.InvariantCulture, out var rate) || rate <= 0)
        {
            MessageBox.Show("Введите корректную ставку.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (StatusBox.SelectedItem is not EquipmentStatus status)
        {
            MessageBox.Show("Выберите статус.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        ResultEquipment = new Equipment
        {
            Name = NameBox.Text.Trim(),
            CategoryId = cat.Id,
            Description = string.IsNullOrWhiteSpace(DescriptionBox.Text) ? null : DescriptionBox.Text.Trim(),
            DailyRate = rate,
            StatusId = status.Id
        };

        DialogResult = true;
    }

    private void Cancel_Click(object sender, RoutedEventArgs e)
    {
        DialogResult = false;
    }
}
