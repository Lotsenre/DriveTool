using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;

namespace ToolDrive.Views.Dialogs;

public partial class RentalDialog : Window
{
    public Rental? ResultRental { get; private set; }
    private decimal _dailyRate;

    public RentalDialog()
    {
        InitializeComponent();
        StartDatePicker.SelectedDate = DateTime.Today;
        EndDatePicker.SelectedDate = DateTime.Today.AddDays(1);
        LoadData();
    }

    private async void LoadData()
    {
        using var db = App.CreateDbContext();
        var clients = await db.Clients.OrderBy(c => c.FullName).ToListAsync();
        // Только доступная техника (status_id = 1)
        var equipment = await db.Equipment
            .Include(e => e.Category)
            .Where(e => e.StatusId == 1)
            .OrderBy(e => e.Name)
            .ToListAsync();

        ClientBox.ItemsSource = clients;
        EquipmentBox.ItemsSource = equipment;
    }

    private void Equipment_SelectionChanged(object sender, System.Windows.Controls.SelectionChangedEventArgs e)
    {
        if (EquipmentBox.SelectedItem is Equipment eq)
        {
            _dailyRate = eq.DailyRate;
            RecalcCost();
        }
    }

    private void Date_Changed(object? sender, System.Windows.Controls.SelectionChangedEventArgs e)
    {
        RecalcCost();
    }

    private void RecalcCost()
    {
        if (StartDatePicker.SelectedDate == null || EndDatePicker.SelectedDate == null || _dailyRate == 0)
        {
            CalcDetails.Text = "Выберите технику и даты";
            TotalCostText.Text = "0 ₽";
            return;
        }

        var days = (EndDatePicker.SelectedDate.Value - StartDatePicker.SelectedDate.Value).Days;
        if (days <= 0)
        {
            CalcDetails.Text = "Дата конца должна быть позже даты начала";
            TotalCostText.Text = "0 ₽";
            return;
        }

        var total = _dailyRate * days;
        CalcDetails.Text = $"{_dailyRate:N2} ₽/день × {days} дн.";
        TotalCostText.Text = $"{total:N2} ₽";
    }

    private void Save_Click(object sender, RoutedEventArgs e)
    {
        if (ClientBox.SelectedItem is not Client client)
        {
            MessageBox.Show("Выберите клиента.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (EquipmentBox.SelectedItem is not Equipment equipment)
        {
            MessageBox.Show("Выберите технику.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (StartDatePicker.SelectedDate == null || EndDatePicker.SelectedDate == null)
        {
            MessageBox.Show("Выберите даты.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var start = StartDatePicker.SelectedDate.Value;
        var end = EndDatePicker.SelectedDate.Value;
        if (end <= start)
        {
            MessageBox.Show("Дата окончания должна быть позже даты начала.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var days = (end - start).Days;
        var totalCost = equipment.DailyRate * days;

        ResultRental = new Rental
        {
            ClientId = client.Id,
            EquipmentId = equipment.Id,
            StartDate = DateOnly.FromDateTime(start),
            EndDate = DateOnly.FromDateTime(end),
            TotalCost = totalCost,
            StatusId = 1 // Активна
        };

        DialogResult = true;
    }

    private void Cancel_Click(object sender, RoutedEventArgs e)
    {
        DialogResult = false;
    }
}
