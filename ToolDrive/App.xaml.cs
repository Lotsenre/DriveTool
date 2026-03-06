using System.Windows;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using ToolDrive.Data;
using ToolDrive.Views;

namespace ToolDrive;

public partial class App : Application
{
    public static DbContextOptions<AppDbContext> DbOptions { get; private set; } = null!;

    protected override void OnStartup(StartupEventArgs e)
    {
        base.OnStartup(e);

        AppContext.SetSwitch("Npgsql.EnableLegacyTimestampBehavior", true);

        DispatcherUnhandledException += (_, args) =>
        {
            MessageBox.Show($"Произошла ошибка:\n{args.Exception.Message}",
                "Ошибка", MessageBoxButton.OK, MessageBoxImage.Error);
            args.Handled = true;
        };

        var config = new ConfigurationBuilder()
            .SetBasePath(AppDomain.CurrentDomain.BaseDirectory)
            .AddJsonFile("appsettings.json", optional: false)
            .Build();

        var connectionString = config.GetConnectionString("DefaultConnection");

        DbOptions = new DbContextOptionsBuilder<AppDbContext>()
            .UseNpgsql(connectionString)
            .Options;

        var login = new LoginWindow();
        login.Show();
    }

    public static AppDbContext CreateDbContext() => new(DbOptions);
}
