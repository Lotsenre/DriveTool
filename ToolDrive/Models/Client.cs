using System;
using System.Collections.Generic;

namespace ToolDrive.Models;

public partial class Client
{
    public int Id { get; set; }

    public string FullName { get; set; } = null!;

    public string? Phone { get; set; }

    public string? Email { get; set; }

    public string? PassportData { get; set; }

    public string ClientType { get; set; } = null!;

    public string? CompanyName { get; set; }

    public DateTime? CreatedAt { get; set; }

    public virtual ICollection<Rental> Rentals { get; set; } = new List<Rental>();

    public override string ToString() => FullName;
}
