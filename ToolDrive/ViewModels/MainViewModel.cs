using System.Windows;
using System.Windows.Controls;
using ToolDrive.Services;
using ToolDrive.ViewModels.Base;
using ToolDrive.Views;
using ToolDrive.Views.Dialogs;
using ToolDrive.Views.Pages;

namespace ToolDrive.ViewModels;

public class MainViewModel : BaseViewModel
{
    private Page? _currentPage;
    public Page? CurrentPage
    {
        get => _currentPage;
        set => SetProperty(ref _currentPage, value);
    }

    private string _currentPageName = "Equipment";
    public string CurrentPageName
    {
        get => _currentPageName;
        set => SetProperty(ref _currentPageName, value);
    }

    public string UserName => AppSession.CurrentUser?.FullName ?? "";
    public string UserRole => AppSession.CurrentRole;

    public bool ShowReports => AppSession.IsAdmin || AppSession.IsManager;
    public bool ShowUsers => AppSession.IsAdmin;

    public RelayCommand NavigateCommand { get; }
    public RelayCommand LogoutCommand { get; }
    public RelayCommand ChangePasswordCommand { get; }

    public MainViewModel()
    {
        NavigateCommand = new RelayCommand(ExecuteNavigate);
        LogoutCommand = new RelayCommand(_ => ExecuteLogout());
        ChangePasswordCommand = new RelayCommand(_ => ExecuteChangePassword());
        NavigateTo("Equipment");
    }

    private void ExecuteNavigate(object? parameter)
    {
        if (parameter is string pageName)
            NavigateTo(pageName);
    }

    private void NavigateTo(string pageName)
    {
        CurrentPageName = pageName;
        CurrentPage = pageName switch
        {
            "Equipment" => new EquipmentPage(),
            "Clients" => new ClientsPage(),
            "Rentals" => new RentalsPage(),
            "Reports" => new ReportsPage(),
            "Users" => new UsersPage(),
            _ => CurrentPage
        };
    }

    private void ExecuteChangePassword()
    {
        var dialog = new ChangePasswordDialog();
        dialog.Owner = Application.Current.Windows.OfType<MainWindow>().FirstOrDefault();
        dialog.ShowDialog();
    }

    private void ExecuteLogout()
    {
        AppSession.Logout();
        var login = new LoginWindow();
        login.Show();
        Application.Current.Windows.OfType<MainWindow>().FirstOrDefault()?.Close();
    }
}
