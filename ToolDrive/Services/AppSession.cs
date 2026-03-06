using ToolDrive.Models;

namespace ToolDrive.Services;

public static class AppSession
{
    public static User? CurrentUser { get; set; }
    public static string CurrentRole { get; set; } = string.Empty;

    public static bool IsAdmin => CurrentRole == "Admin";
    public static bool IsManager => CurrentRole == "Manager";
    public static bool IsOperator => CurrentRole == "Operator";
    public static bool IsAdminOrManager => IsAdmin || IsManager;

    public static event Action? OnLogout;

    public static void Login(User user, string roleName)
    {
        CurrentUser = user;
        CurrentRole = roleName;
    }

    public static void Logout()
    {
        CurrentUser = null;
        CurrentRole = string.Empty;
        OnLogout?.Invoke();
    }
}
