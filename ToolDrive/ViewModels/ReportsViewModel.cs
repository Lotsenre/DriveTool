using System.Collections.ObjectModel;
using System.Windows;
using Microsoft.EntityFrameworkCore;
using OxyPlot;
using OxyPlot.Axes;
using OxyPlot.Series;
using ToolDrive.Models;
using ToolDrive.ViewModels.Base;

namespace ToolDrive.ViewModels;

public class ReportsViewModel : BaseViewModel
{
    // ── Active rentals ──
    private ObservableCollection<Rental> _activeRentals = new();
    public ObservableCollection<Rental> ActiveRentals
    {
        get => _activeRentals;
        set => SetProperty(ref _activeRentals, value);
    }

    // ── Revenue ──
    private DateTime _revenueFrom = DateTime.Today.AddMonths(-3);
    public DateTime RevenueFrom
    {
        get => _revenueFrom;
        set => SetProperty(ref _revenueFrom, value);
    }

    private DateTime _revenueTo = DateTime.Today;
    public DateTime RevenueTo
    {
        get => _revenueTo;
        set => SetProperty(ref _revenueTo, value);
    }

    private decimal _totalRevenue;
    public decimal TotalRevenue
    {
        get => _totalRevenue;
        set => SetProperty(ref _totalRevenue, value);
    }

    private PlotModel _revenueChart = new();
    public PlotModel RevenueChart
    {
        get => _revenueChart;
        set => SetProperty(ref _revenueChart, value);
    }

    // ── Equipment utilization ──
    private ObservableCollection<EquipmentUtilization> _utilization = new();
    public ObservableCollection<EquipmentUtilization> Utilization
    {
        get => _utilization;
        set => SetProperty(ref _utilization, value);
    }

    // ── Top clients ──
    private ObservableCollection<TopClient> _topClients = new();
    public ObservableCollection<TopClient> TopClients
    {
        get => _topClients;
        set => SetProperty(ref _topClients, value);
    }

    private bool _isLoading;
    public bool IsLoading
    {
        get => _isLoading;
        set => SetProperty(ref _isLoading, value);
    }

    public RelayCommand RefreshCommand { get; }
    public RelayCommand CalcRevenueCommand { get; }

    public ReportsViewModel()
    {
        RefreshCommand = new RelayCommand(async _ => await LoadAll());
        CalcRevenueCommand = new RelayCommand(async _ => await LoadRevenue());
        _ = LoadAll();
    }

    private async Task LoadAll()
    {
        IsLoading = true;
        try
        {
            await LoadActiveRentals();
            await LoadRevenue();
            await LoadUtilization();
            await LoadTopClients();
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Ошибка загрузки отчётов: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
        }
        finally
        {
            IsLoading = false;
        }
    }

    private async Task LoadActiveRentals()
    {
        using var db = App.CreateDbContext();
        var active = await db.Rentals
            .Include(r => r.Client)
            .Include(r => r.Equipment)
            .Include(r => r.Status)
            .Where(r => r.StatusId == 1)
            .OrderBy(r => r.EndDate)
            .ToListAsync();
        ActiveRentals = new ObservableCollection<Rental>(active);
    }

    private async Task LoadRevenue()
    {
        using var db = App.CreateDbContext();
        var from = DateOnly.FromDateTime(RevenueFrom);
        var to = DateOnly.FromDateTime(RevenueTo);

        var completed = await db.Rentals
            .Where(r => r.StatusId == 2 && r.EndDate >= from && r.EndDate <= to)
            .ToListAsync();

        TotalRevenue = completed.Sum(r => r.TotalCost);

        var grouped = completed
            .GroupBy(r => new { r.EndDate.Year, r.EndDate.Month })
            .OrderBy(g => g.Key.Year).ThenBy(g => g.Key.Month)
            .ToList();

        var model = new PlotModel
        {
            Background = OxyColor.FromRgb(0x1A, 0x1A, 0x1A),
            PlotAreaBorderColor = OxyColor.FromRgb(0x2D, 0x2D, 0x2D),
            TextColor = OxyColor.FromRgb(0xF5, 0xF5, 0xF0)
        };

        var categoryAxis = new CategoryAxis
        {
            Position = AxisPosition.Left,
            TicklineColor = OxyColor.FromRgb(0x2D, 0x2D, 0x2D),
            TextColor = OxyColor.FromRgb(0x6B, 0x6B, 0x6B)
        };

        var valueAxis = new LinearAxis
        {
            Position = AxisPosition.Bottom,
            Minimum = 0,
            TicklineColor = OxyColor.FromRgb(0x2D, 0x2D, 0x2D),
            TextColor = OxyColor.FromRgb(0x6B, 0x6B, 0x6B),
            StringFormat = "N0"
        };

        var series = new BarSeries
        {
            FillColor = OxyColor.FromRgb(0xFF, 0xCC, 0x02),
            StrokeColor = OxyColors.Transparent,
            StrokeThickness = 0
        };

        foreach (var g in grouped)
        {
            categoryAxis.Labels.Add($"{g.Key.Month:D2}.{g.Key.Year}");
            series.Items.Add(new BarItem((double)g.Sum(r => r.TotalCost)));
        }

        model.Axes.Add(categoryAxis);
        model.Axes.Add(valueAxis);
        model.Series.Add(series);
        RevenueChart = model;
    }

    private async Task LoadUtilization()
    {
        using var db = App.CreateDbContext();
        var equipment = await db.Equipment
            .Include(e => e.Category)
            .Include(e => e.Rentals.Where(r => r.StatusId == 2))
            .ToListAsync();

        var data = equipment
            .OrderByDescending(e => e.Rentals.Count)
            .Select(e => new EquipmentUtilization
            {
                Name = e.Name,
                Category = e.Category.Name,
                RentalCount = e.Rentals.Count,
                TotalDays = e.Rentals.Sum(r => r.EndDate.DayNumber - r.StartDate.DayNumber),
                TotalRevenue = e.Rentals.Sum(r => r.TotalCost)
            })
            .ToList();
        Utilization = new ObservableCollection<EquipmentUtilization>(data);
    }

    private async Task LoadTopClients()
    {
        using var db = App.CreateDbContext();
        var data = await db.Clients
            .Include(c => c.Rentals.Where(r => r.StatusId == 2))
            .Where(c => c.Rentals.Any())
            .OrderByDescending(c => c.Rentals.Sum(r => r.TotalCost))
            .Select(c => new TopClient
            {
                FullName = c.FullName,
                RentalCount = c.Rentals.Count,
                TotalSpent = c.Rentals.Sum(r => r.TotalCost)
            })
            .ToListAsync();
        TopClients = new ObservableCollection<TopClient>(data);
    }
}

public class EquipmentUtilization
{
    public string Name { get; set; } = "";
    public string Category { get; set; } = "";
    public int RentalCount { get; set; }
    public int TotalDays { get; set; }
    public decimal TotalRevenue { get; set; }
}

public class TopClient
{
    public string FullName { get; set; } = "";
    public int RentalCount { get; set; }
    public decimal TotalSpent { get; set; }
}
