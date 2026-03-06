using System.Collections.ObjectModel;
using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views.Dialogs;

namespace ToolDrive.ViewModels;

public class UsersViewModel : BaseViewModel
{
    private ObservableCollection<User> _users = new();
    public ObservableCollection<User> Users
    {
        get => _users;
        set => SetProperty(ref _users, value);
    }

    private User? _selectedUser;
    public User? SelectedUser
    {
        get => _selectedUser;
        set => SetProperty(ref _selectedUser, value);
    }

    private bool _isLoading;
    public bool IsLoading
    {
        get => _isLoading;
        set => SetProperty(ref _isLoading, value);
    }

    public RelayCommand AddCommand { get; }
    public RelayCommand EditCommand { get; }
    public RelayCommand ToggleBlockCommand { get; }
    public RelayCommand DeleteCommand { get; }
    public RelayCommand RefreshCommand { get; }

    public UsersViewModel()
    {
        AddCommand = new RelayCommand(async _ => await AddUser());
        EditCommand = new RelayCommand(async _ => await EditUser(), _ => SelectedUser != null);
        ToggleBlockCommand = new RelayCommand(async _ => await ToggleBlock(), _ => SelectedUser != null);
        DeleteCommand = new RelayCommand(async _ => await DeleteUser(), _ => SelectedUser != null);
        RefreshCommand = new RelayCommand(async _ => await LoadData());
        _ = LoadData();
    }

    private async Task LoadData()
    {
        IsLoading = true;
        try
        {
            using var db = App.CreateDbContext();
            var users = await db.Users
                .Include(u => u.Role)
                .OrderByDescending(u => u.CreatedAt)
                .ToListAsync();
            Users = new ObservableCollection<User>(users);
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

    private async Task AddUser()
    {
        var dialog = new UserDialog();
        if (dialog.ShowDialog() == true && dialog.ResultUser != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                dialog.ResultUser.PasswordHash = BCrypt.Net.BCrypt.HashPassword(dialog.PlainPassword, 11);
                db.Users.Add(dialog.ResultUser);
                await db.SaveChangesAsync();
                await LoadData();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка сохранения: {ex.Message}", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }

    private async Task EditUser()
    {
        if (SelectedUser == null) return;

        var dialog = new UserDialog(SelectedUser);
        if (dialog.ShowDialog() == true && dialog.ResultUser != null)
        {
            try
            {
                using var db = App.CreateDbContext();
                var entity = await db.Users.FindAsync(SelectedUser.Id);
                if (entity != null)
                {
                    entity.Login = dialog.ResultUser.Login;
                    entity.FullName = dialog.ResultUser.FullName;
                    entity.RoleId = dialog.ResultUser.RoleId;

                    if (!string.IsNullOrEmpty(dialog.PlainPassword))
                        entity.PasswordHash = BCrypt.Net.BCrypt.HashPassword(dialog.PlainPassword, 11);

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

    private async Task ToggleBlock()
    {
        if (SelectedUser == null) return;

        if (SelectedUser.Id == AppSession.CurrentUser?.Id)
        {
            MessageBox.Show("Нельзя заблокировать свою учётную запись.", "Запрещено", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var action = SelectedUser.IsActive ? "заблокировать" : "разблокировать";
        var result = MessageBox.Show($"{action.ToUpper()} пользователя «{SelectedUser.Login}»?",
            "Подтверждение", MessageBoxButton.YesNo, MessageBoxImage.Question);

        if (result == MessageBoxResult.Yes)
        {
            try
            {
                using var db = App.CreateDbContext();
                var entity = await db.Users.FindAsync(SelectedUser.Id);
                if (entity != null)
                {
                    entity.IsActive = !entity.IsActive;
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

    private async Task DeleteUser()
    {
        if (SelectedUser == null) return;

        if (SelectedUser.Id == AppSession.CurrentUser?.Id)
        {
            MessageBox.Show("Нельзя удалить свою учётную запись.", "Запрещено", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        using var db = App.CreateDbContext();

        var hasActiveRentals = await db.Rentals
            .AnyAsync(r => r.CreatedBy == SelectedUser.Id && r.StatusId == 1);

        if (hasActiveRentals)
        {
            MessageBox.Show("Нельзя удалить пользователя — у него есть активные аренды.", "Запрещено", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var userRentals = await db.Rentals
            .Where(r => r.CreatedBy == SelectedUser.Id)
            .ToListAsync();

        var message = userRentals.Count > 0
            ? $"Удалить пользователя «{SelectedUser.Login}»?\n\nТакже будут удалены созданные им аренды ({userRentals.Count} записей)."
            : $"Удалить пользователя «{SelectedUser.Login}»?";

        var result = MessageBox.Show(message, "Подтверждение",
            MessageBoxButton.YesNo, MessageBoxImage.Question);

        if (result == MessageBoxResult.Yes)
        {
            try
            {
                if (userRentals.Count > 0)
                    db.Rentals.RemoveRange(userRentals);

                var entity = await db.Users.FindAsync(SelectedUser.Id);
                if (entity != null)
                    db.Users.Remove(entity);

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
