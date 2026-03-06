using System.Windows;
using System.Windows.Input;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;

namespace ToolDrive.Views;

public partial class RegisterWindow : Window
{
    public RegisterWindow()
    {
        InitializeComponent();
    }

    private async void Register_Click(object sender, RoutedEventArgs e)
    {
        ErrorText.Visibility = Visibility.Collapsed;

        var fullName = FullNameBox.Text.Trim();
        var login = LoginBox.Text.Trim();
        var password = PasswordBox.Password;
        var confirmPassword = ConfirmPasswordBox.Password;

        // Validation
        if (string.IsNullOrWhiteSpace(fullName))
        {
            ShowError("Введите ФИО."); return;
        }

        if (string.IsNullOrWhiteSpace(login))
        {
            ShowError("Введите логин."); return;
        }

        if (login.Length < 3)
        {
            ShowError("Логин должен быть не менее 3 символов."); return;
        }

        if (string.IsNullOrWhiteSpace(password))
        {
            ShowError("Введите пароль."); return;
        }

        if (password.Length < 6)
        {
            ShowError("Пароль должен быть не менее 6 символов."); return;
        }

        if (password != confirmPassword)
        {
            ShowError("Пароли не совпадают."); return;
        }

        LoadingBar.Visibility = Visibility.Visible;

        try
        {
            using var db = App.CreateDbContext();

            // Check if login already exists
            var exists = await db.Users.AnyAsync(u => u.Login == login);
            if (exists)
            {
                ShowError("Пользователь с таким логином уже существует.");
                return;
            }

            // Get Operator role (default for self-registration)
            var operatorRole = await db.Roles.FirstOrDefaultAsync(r => r.Name == "Operator");
            if (operatorRole == null)
            {
                ShowError("Ошибка: роль Operator не найдена в БД.");
                return;
            }

            var hash = BCrypt.Net.BCrypt.HashPassword(password, 11);

            var user = new User
            {
                Login = login,
                PasswordHash = hash,
                FullName = fullName,
                RoleId = operatorRole.Id,
                IsActive = true
            };

            db.Users.Add(user);
            await db.SaveChangesAsync();

            MessageBox.Show("Регистрация прошла успешно!\nВы можете войти с вашим логином и паролем.",
                "Готово", MessageBoxButton.OK, MessageBoxImage.Information);

            var loginWindow = new LoginWindow();
            loginWindow.Show();
            Close();
        }
        catch (Exception ex)
        {
            ShowError($"Ошибка: {ex.Message}");
        }
        finally
        {
            LoadingBar.Visibility = Visibility.Collapsed;
        }
    }

    private void ShowError(string message)
    {
        ErrorText.Text = message;
        ErrorText.Visibility = Visibility.Visible;
        LoadingBar.Visibility = Visibility.Collapsed;
    }

    private void BackToLogin_Click(object sender, MouseButtonEventArgs e)
    {
        var loginWindow = new LoginWindow();
        loginWindow.Show();
        Close();
    }
}
