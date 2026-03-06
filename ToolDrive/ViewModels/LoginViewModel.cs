using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views;

namespace ToolDrive.ViewModels;

public class LoginViewModel : BaseViewModel
{
    private string _login = string.Empty;
    public string Login
    {
        get => _login;
        set => SetProperty(ref _login, value);
    }

    private string _errorMessage = string.Empty;
    public string ErrorMessage
    {
        get => _errorMessage;
        set => SetProperty(ref _errorMessage, value);
    }

    private bool _isLoading;
    public bool IsLoading
    {
        get => _isLoading;
        set => SetProperty(ref _isLoading, value);
    }

    public RelayCommand LoginCommand { get; }

    public LoginViewModel()
    {
        LoginCommand = new RelayCommand(async _ => await ExecuteLoginAsync(), _ => !IsLoading);
    }

    public string Password { get; set; } = string.Empty;

    public async Task ExecuteLoginAsync()
    {
        ErrorMessage = string.Empty;

        if (string.IsNullOrWhiteSpace(Login) || string.IsNullOrWhiteSpace(Password))
        {
            ErrorMessage = "Введите логин и пароль";
            return;
        }

        IsLoading = true;
        try
        {
            using var db = App.CreateDbContext();
            var user = await db.Users
                .Include(u => u.Role)
                .FirstOrDefaultAsync(u => u.Login == Login);

            if (user == null)
            {
                ErrorMessage = "Пользователь не найден";
                return;
            }

            if (!user.IsActive)
            {
                ErrorMessage = "Учётная запись заблокирована";
                return;
            }

            if (!BCrypt.Net.BCrypt.Verify(Password, user.PasswordHash))
            {
                ErrorMessage = "Неверный пароль";
                return;
            }

            user.LastLoginAt = DateTime.UtcNow;
            await db.SaveChangesAsync();

            AppSession.Login(user, user.Role.Name);

            var mainWindow = new MainWindow();
            mainWindow.Show();

            OnLoginSuccess?.Invoke();
        }
        catch (Exception ex)
        {
            ErrorMessage = $"Ошибка подключения: {ex.Message}";
        }
        finally
        {
            IsLoading = false;
        }
    }

    public event Action? OnLoginSuccess;
}
