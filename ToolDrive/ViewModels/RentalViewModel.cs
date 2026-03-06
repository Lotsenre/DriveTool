using System.Collections.ObjectModel;
using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views.Dialogs;

namespace ToolDrive.ViewModels;

public class RentalViewModel : BaseViewModel
{
    private ObservableCollection<Rental> _rentals = new();
    public ObservableCollection<Rental> Rentals
    {
        get => _rentals;
        set => SetProperty(ref _rentals, value);
    }

    private Rental? _selectedRental;
    public Rental? SelectedRental
    {
        get => _selectedRental;
        set => SetProperty(ref _selectedRental, value);
    }

    private ObservableCollection<RentalStatus> _statuses = new();
    public ObservableCollection<RentalStatus> Statuses
    {
        get => _statuses;
        set => SetProperty(ref _statuses, value);
    }

    private RentalStatus? _selectedStatus;
    public RentalStatus? SelectedStatus
    {
        get => _selectedStatus;
        set { SetProperty(ref _selectedStatus, value); ApplyFilter(); }
    }

    private DateTime? _dateFrom;
    public DateTime? DateFrom
    {
        get => _dateFrom;
        set { SetProperty(ref _dateFrom, value); ApplyFilter(); }
    }

    private DateTime? _dateTo;
    public DateTime? DateTo
    {
        get => _dateTo;
        set { SetProperty(ref _dateTo, value); ApplyFilter(); }
    }

    private bool _isLoading;
    public bool IsLoading
    {
        get => _isLoading;
        set => SetProperty(ref _isLoading, value);
    }

    public bool CanComplete => AppSession.IsAdminOrManager;

    private List<Rental> _allRentals = new();

    public RelayCommand NewRentalCommand { get; }
    public RelayCommand CompleteCommand { get; }
    public RelayCommand CancelRentalCommand { get; }
    public RelayCommand RefreshCommand { get; }
    public RelayCommand ClearFilterCommand { get; }

    public RentalViewModel()
    {
        NewRentalCommand = new RelayCommand(async _ => await CreateRental());
        CompleteCommand = new RelayCommand(async _ => await ChangeStatus(2), _ => CanComplete && SelectedRental?.StatusId == 1);
        CancelRentalCommand = new RelayCommand(async _ => await ChangeStatus(3), _ => CanComplete && SelectedRental?.StatusId == 1);
        RefreshCommand = new RelayCommand(async _ => await LoadData());
        ClearFilterCommand = new RelayCommand(_ => { SelectedStatus = null; DateFrom = null; DateTo = null; });
        _ = LoadData();
    }

    private async Task LoadData()
    {
        IsLoading = true;
        try
        {
            using var db = App.CreateDbContext();
            _allRentals = await db.Rentals
                .Include(r => r.Client)
                .Include(r => r.Equipment)
                .Include(r => r.Status)
                .Include(r => r.CreatedByNavigation)
                .OrderByDescending(r => r.CreatedAt)
                .ToListAsync();

            Statuses = new ObservableCollection<RentalStatus>(
                await db.RentalStatuses.OrderBy(s => s.Id).ToListAsync());
            ApplyFilter();
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Ошибка загрузки: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
        }
        finally
        {
            IsLoading = false;
        }
    }

    private void ApplyFilter()
    {
        var filtered = _allRentals.AsEnumerable();

        if (SelectedStatus != null)
            filtered = filtered.Where(r => r.StatusId == SelectedStatus.Id);

        if (DateFrom.HasValue)
            filtered = filtered.Where(r => r.StartDate >= DateOnly.FromDateTime(DateFrom.Value));

        if (DateTo.HasValue)
            filtered = filtered.Where(r => r.EndDate <= DateOnly.FromDateTime(DateTo.Value));

        Rentals = new ObservableCollection<Rental>(filtered);
    }

    private async Task CreateRental()
    {
        var dialog = new RentalDialog();
        if (dialog.ShowDialog() == true && dialog.ResultRental != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                dialog.ResultRental.CreatedBy = AppSession.CurrentUser?.Id;
                db.Rentals.Add(dialog.ResultRental);

                // Техника → "В аренде" (status_id = 2)
                var equipment = await db.Equipment.FindAsync(dialog.ResultRental.EquipmentId);
                if (equipment != null)
                    equipment.StatusId = 2;

                await db.SaveChangesAsync();
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка создания: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }

    private async Task ChangeStatus(int newStatusId)
    {
        if (SelectedRental == null) return;

        var statusName = newStatusId == 2 ? "завершить" : "отменить";
        var result = MessageBox.Show($"Вы уверены, что хотите {statusName} аренду?",
            "Подтверждение", MessageBoxButton.YesNo, MessageBoxImage.Question);

        if (result != MessageBoxResult.Yes) return;

        try
        {
            using var db = App.CreateDbContext();
            var rental = await db.Rentals.FindAsync(SelectedRental.Id);
            if (rental != null)
            {
                rental.StatusId = newStatusId;

                // Техника → "Доступна" (status_id = 1)
                var equipment = await db.Equipment.FindAsync(rental.EquipmentId);
                if (equipment != null)
                    equipment.StatusId = 1;

                await db.SaveChangesAsync();
            }
            await LoadData();
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Ошибка: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }
}
