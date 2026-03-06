using System.Windows.Controls;
using ToolDrive.ViewModels.Base;

namespace ToolDrive.Services;

public class NavigationService : BaseViewModel
{
    private Page? _currentPage;
    public Page? CurrentPage
    {
        get => _currentPage;
        set => SetProperty(ref _currentPage, value);
    }

    public void NavigateTo(Page page)
    {
        CurrentPage = page;
    }
}
