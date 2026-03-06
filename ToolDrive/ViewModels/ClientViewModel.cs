using System.Collections.ObjectModel;
using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views.Dialogs;

namespace ToolDrive.ViewModels;

public class ClientViewModel : BaseViewModel
{
    private ObservableCollection<Client> _clients = new();
    public ObservableCollection<Client> Clients
    {
        get => _clients;
        set => SetProperty(ref _clients, value);
    }

    private Client? _selectedClient;
    public Client? SelectedClient
    {
        get => _selectedClient;
        set => SetProperty(ref _selectedClient, value);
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

    private List<Client> _allClients = new();

    public RelayCommand AddCommand { get; }
    public RelayCommand EditCommand { get; }
    public RelayCommand DeleteCommand { get; }
    public RelayCommand RefreshCommand { get; }

    public ClientViewModel()
    {
        AddCommand = new RelayCommand(async _ => await AddClient(), _ => CanAddEdit);
        EditCommand = new RelayCommand(async _ => await EditClient(), _ => CanAddEdit && SelectedClient != null);
        DeleteCommand = new RelayCommand(async _ => await DeleteClient(), _ => CanDelete && SelectedClient != null);
        RefreshCommand = new RelayCommand(async _ => await LoadData());
        _ = LoadData();
    }

    private async Task LoadData()
    {
        IsLoading = true;
        try
        {
            using var db = App.CreateDbContext();
            _allClients = await db.Clients.OrderByDescending(c => c.CreatedAt).ToListAsync();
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
        var filtered = _allClients.AsEnumerable();
        if (!string.IsNullOrWhiteSpace(SearchText))
        {
            filtered = filtered.Where(c =>
                c.FullName.Contains(SearchText, StringComparison.OrdinalIgnoreCase) ||
                (c.Phone?.Contains(SearchText, StringComparison.OrdinalIgnoreCase) ?? false) ||
                (c.CompanyName?.Contains(SearchText, StringComparison.OrdinalIgnoreCase) ?? false));
        }
        Clients = new ObservableCollection<Client>(filtered);
    }

    private async Task AddClient()
    {
        var dialog = new ClientDialog();
        if (dialog.ShowDialog() == true && dialog.ResultClient != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                db.Clients.Add(dialog.ResultClient);
                await db.SaveChangesAsync();
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка сохранения: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }

    private async Task EditClient()
    {
        if (SelectedClient == null) return;

        var dialog = new ClientDialog(SelectedClient);
        if (dialog.ShowDialog() == true && dialog.ResultClient != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                var entity = await db.Clients.FindAsync(SelectedClient.Id);
                if (entity != null)
                {
                    entity.FullName = dialog.ResultClient.FullName;
                    entity.Phone = dialog.ResultClient.Phone;
                    entity.Email = dialog.ResultClient.Email;
                    entity.PassportData = dialog.ResultClient.PassportData;
                    entity.ClientType = dialog.ResultClient.ClientType;
                    entity.CompanyName = dialog.ResultClient.CompanyName;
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

    private async Task DeleteClient()
    {
        if (SelectedClient == null) return;

        using var db = App.CreateDbContext();

        var hasActiveRentals = await db.Rentals
            .AnyAsync(r => r.ClientId == SelectedClient.Id && r.StatusId == 1);

        if (hasActiveRentals)
        {
            MessageBox.Show("Нельзя удалить клиента с активными арендами.", "Запрещено", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var closedRentals = await db.Rentals
            .Where(r => r.ClientId == SelectedClient.Id)
            .ToListAsync();

        var message = closedRentals.Count > 0
            ? $"Удалить «{SelectedClient.FullName}»?\n\nТакже будет удалена история аренд ({closedRentals.Count} записей)."
            : $"Удалить «{SelectedClient.FullName}»?";

        var result = MessageBox.Show(message, "Подтверждение",
            MessageBoxButton.YesNo, MessageBoxImage.Question);

        if (result == MessageBoxResult.Yes)
        {
            try
            {
                if (closedRentals.Count > 0)
                    db.Rentals.RemoveRange(closedRentals);

                var entity = await db.Clients.FindAsync(SelectedClient.Id);
                if (entity != null)
                    db.Clients.Remove(entity);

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
