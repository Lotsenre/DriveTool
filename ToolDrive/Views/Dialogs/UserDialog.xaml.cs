using System.Windows;
using Microsoft.EntityFrameworkCore;
using ToolDrive.Models;

namespace ToolDrive.Views.Dialogs;

public partial class UserDialog : Window
{
    public User? ResultUser { get; private set; }
    public string PlainPassword { get; private set; } = string.Empty;
    private readonly User? _existing;

    public UserDialog(User? existing = null)
    {
        InitializeComponent();
        _existing = existing;
        LoadData();
    }

    private async void LoadData()
    {
        using var db = App.CreateDbContext();
        var roles = await db.Roles.OrderBy(r => r.Id).ToListAsync();
        RoleBox.ItemsSource = roles;

        if (_existing != null)
        {
            LoginBox.Text = _existing.Login;
            FullNameBox.Text = _existing.FullName;
            RoleBox.SelectedItem = roles.FirstOrDefault(r => r.Id == _existing.RoleId);
            PasswordHint.Text = "Оставьте пустым, чтобы не менять пароль";
        }
    }

    private void Save_Click(object sender, RoutedEventArgs e)
    {
        if (string.IsNullOrWhiteSpace(LoginBox.Text))
        {
            MessageBox.Show("Введите логин.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (string.IsNullOrWhiteSpace(FullNameBox.Text))
        {
            MessageBox.Show("Введите имя.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        if (RoleBox.SelectedItem is not Role role)
        {
            MessageBox.Show("Выберите роль.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var password = PasswordBox.Password;
        if (_existing == null && string.IsNullOrEmpty(password))
        {
            MessageBox.Show("Введите пароль для нового пользователя.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        PlainPassword = password;

        ResultUser = new User
        {
            Login = LoginBox.Text.Trim(),
            FullName = FullNameBox.Text.Trim(),
            RoleId = role.Id,
            PasswordHash = "",
            IsActive = true
        };

        DialogResult = true;
    }

    private void Cancel_Click(object sender, RoutedEventArgs e)
    {
        DialogResult = false;
    }
}
