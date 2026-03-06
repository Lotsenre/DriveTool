using System.Windows;
using ToolDrive.Models;

namespace ToolDrive.Views.Dialogs;

public partial class ClientDialog : Window
{
    public Client? ResultClient { get; private set; }
    private readonly Client? _existing;

    public ClientDialog(Client? existing = null)
    {
        InitializeComponent();
        _existing = existing;

        if (_existing != null)
        {
            FullNameBox.Text = _existing.FullName;
            PhoneBox.Text = _existing.Phone;
            EmailBox.Text = _existing.Email;
            PassportBox.Text = _existing.PassportData;
            CompanyBox.Text = _existing.CompanyName;

            if (_existing.ClientType == "legal")
            {
                LegalRadio.IsChecked = true;
            }
        }
    }

    private void ClientType_Changed(object sender, RoutedEventArgs e)
    {
        if (CompanyPanel != null)
            CompanyPanel.Visibility = LegalRadio.IsChecked == true ? Visibility.Visible : Visibility.Collapsed;
    }

    private void Save_Click(object sender, RoutedEventArgs e)
    {
        if (string.IsNullOrWhiteSpace(FullNameBox.Text))
        {
            MessageBox.Show("Введите ФИО / наименование.", "Ошибка", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var clientType = LegalRadio.IsChecked == true ? "legal" : "physical";

        ResultClient = new Client
        {
            FullName = FullNameBox.Text.Trim(),
            Phone = string.IsNullOrWhiteSpace(PhoneBox.Text) ? null : PhoneBox.Text.Trim(),
            Email = string.IsNullOrWhiteSpace(EmailBox.Text) ? null : EmailBox.Text.Trim(),
            PassportData = string.IsNullOrWhiteSpace(PassportBox.Text) ? null : PassportBox.Text.Trim(),
            ClientType = clientType,
            CompanyName = clientType == "legal" && !string.IsNullOrWhiteSpace(CompanyBox.Text)
                ? CompanyBox.Text.Trim() : null
        };

        DialogResult = true;
    }

    private void Cancel_Click(object sender, RoutedEventArgs e)
    {
        DialogResult = false;
    }
}
