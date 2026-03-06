using System.Collections.ObjectModel;
using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views.Dialogs;

namespace ToolDrive.ViewModels;

public class EquipmentViewModel : BaseViewModel
{
    private ObservableCollection<Equipment> _equipment = new();
    public ObservableCollection<Equipment> Equipment
    {
        get => _equipment;
        set => SetProperty(ref _equipment, value);
    }

    private Equipment? _selectedEquipment;
    public Equipment? SelectedEquipment
    {
        get => _selectedEquipment;
        set => SetProperty(ref _selectedEquipment, value);
    }

    private ObservableCollection<Category> _categories = new();
    public ObservableCollection<Category> Categories
    {
        get => _categories;
        set => SetProperty(ref _categories, value);
    }

    private ObservableCollection<EquipmentStatus> _statuses = new();
    public ObservableCollection<EquipmentStatus> Statuses
    {
        get => _statuses;
        set => SetProperty(ref _statuses, value);
    }

    private Category? _selectedCategory;
    public Category? SelectedCategory
    {
        get => _selectedCategory;
        set { SetProperty(ref _selectedCategory, value); ApplyFilter(); }
    }

    private EquipmentStatus? _selectedStatus;
    public EquipmentStatus? SelectedStatus
    {
        get => _selectedStatus;
        set { SetProperty(ref _selectedStatus, value); ApplyFilter(); }
    }

    private string _searchText = string.Empty;
    public string SearchText
    {
        get => _searchText;
        set { SetProperty(ref _searchText, value); ApplyFilter(); }
    }

    private bool _isLoading;
    public bool IsLoading
    {
        get => _isLoading;
        set => SetProperty(ref _isLoading, value);
    }

    public bool CanAddEdit => AppSession.IsAdminOrManager;
    public bool CanDelete => AppSession.IsAdmin;

    private List<Equipment> _allEquipment = new();

    public RelayCommand AddCommand { get; }
    public RelayCommand EditCommand { get; }
    public RelayCommand DeleteCommand { get; }
    public RelayCommand RefreshCommand { get; }
    public RelayCommand ClearFilterCommand { get; }

    public EquipmentViewModel()
    {
        AddCommand = new RelayCommand(async _ => await AddEquipment(), _ => CanAddEdit);
        EditCommand = new RelayCommand(async _ => await EditEquipment(), _ => CanAddEdit && SelectedEquipment != null);
        DeleteCommand = new RelayCommand(async _ => await DeleteEquipment(), _ => CanDelete && SelectedEquipment != null);
        RefreshCommand = new RelayCommand(async _ => await LoadData());
        ClearFilterCommand = new RelayCommand(_ => { SelectedCategory = null; SelectedStatus = null; SearchText = ""; });
        _ = LoadData();
    }

    private async Task LoadData()
    {
        IsLoading = true;
        try
        {
            using var db = App.CreateDbContext();
            _allEquipment = await db.Equipment
                .Include(e => e.Category)
                .Include(e => e.Status)
                .OrderByDescending(e => e.CreatedAt)
                .ToListAsync();

            Categories = new ObservableCollection<Category>(await db.Categories.OrderBy(c => c.Name).ToListAsync());
            Statuses = new ObservableCollection<EquipmentStatus>(await db.EquipmentStatuses.OrderBy(s => s.Name).ToListAsync());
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
        var filtered = _allEquipment.AsEnumerable();

        if (SelectedCategory != null)
            filtered = filtered.Where(e => e.CategoryId == SelectedCategory.Id);

        if (SelectedStatus != null)
            filtered = filtered.Where(e => e.StatusId == SelectedStatus.Id);

        if (!string.IsNullOrWhiteSpace(SearchText))
            filtered = filtered.Where(e => e.Name.Contains(SearchText, StringComparison.OrdinalIgnoreCase));

        Equipment = new ObservableCollection<Equipment>(filtered);
    }

    private async Task AddEquipment()
    {
        var dialog = new EquipmentDialog();
        if (dialog.ShowDialog() == true && dialog.ResultEquipment != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                db.Equipment.Add(dialog.ResultEquipment);
                await db.SaveChangesAsync();
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка сохранения: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }

    private async Task EditEquipment()
    {
        if (SelectedEquipment == null) return;

        var dialog = new EquipmentDialog(SelectedEquipment);
        if (dialog.ShowDialog() == true && dialog.ResultEquipment != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                var entity = await db.Equipment.FindAsync(SelectedEquipment.Id);
                if (entity != null)
                {
                    entity.Name = dialog.ResultEquipment.Name;
                    entity.CategoryId = dialog.ResultEquipment.CategoryId;
                    entity.Description = dialog.ResultEquipment.Description;
                    entity.DailyRate = dialog.ResultEquipment.DailyRate;
                    entity.StatusId = dialog.ResultEquipment.StatusId;
                    await db.SaveChangesAsync();
                }
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка сохранения: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }

    private async Task DeleteEquipment()
    {
        if (SelectedEquipment == null) return;

        using var db = App.CreateDbContext();

        var hasActiveRentals = await db.Rentals
            .AnyAsync(r => r.EquipmentId == SelectedEquipment.Id && r.StatusId == 1);

        if (hasActiveRentals)
        {
            MessageBox.Show("Нельзя удалить технику с активными арендами.", "Запрещено", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var closedRentals = await db.Rentals
            .Where(r => r.EquipmentId == SelectedEquipment.Id)
            .ToListAsync();

        var message = closedRentals.Count > 0
            ? $"Удалить «{SelectedEquipment.Name}»?\n\nТакже будет удалена история аренд ({closedRentals.Count} записей)."
            : $"Удалить «{SelectedEquipment.Name}»?";

        var result = MessageBox.Show(message, "Подтверждение",
            MessageBoxButton.YesNo, MessageBoxImage.Question);

        if (result == MessageBoxResult.Yes)
        {
            try
            {
                if (closedRentals.Count > 0)
                    db.Rentals.RemoveRange(closedRentals);

                var entity = await db.Equipment.FindAsync(SelectedEquipment.Id);
                if (entity != null)
                    db.Equipment.Remove(entity);

                await db.SaveChangesAsync();
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка удаления: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }
}
