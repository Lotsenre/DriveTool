using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using ToolDrive.ViewModels;

namespace ToolDrive.Views;

public partial class LoginWindow : Window
{
    public LoginWindow()
    {
        InitializeComponent();
        var vm = (LoginViewModel)DataContext;
        vm.OnLoginSuccess += () => Close();
    }

    private async void LoginButton_Click(object sender, RoutedEventArgs e)
    {
        await DoLogin();
    }

    private async void PasswordBox_KeyDown(object sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter)
            await DoLogin();
    }

    private async Task DoLogin()
    {
        var vm = (LoginViewModel)DataContext;
        vm.Password = PasswordBox.Password;

        ErrorText.Visibility = Visibility.Collapsed;

        try
        {
            await vm.ExecuteLoginAsync();
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Ошибка: {ex.Message}\n\n{ex.StackTrace}", "Ошибка входа",
                MessageBoxButton.OK, MessageBoxImage.Error);
        }

        if (!string.IsNullOrEmpty(vm.ErrorMessage))
        {
            ErrorText.Text = vm.ErrorMessage;
            ErrorText.Visibility = Visibility.Visible;
        }
    }

    private void GoToRegister_Click(object sender, MouseButtonEventArgs e)
    {
        var registerWindow = new RegisterWindow();
        registerWindow.Show();
        Close();
    }
}
