using System;
using System.Collections.Generic;

namespace ToolDrive.Models;

public partial class RentalStatus
{
    public int Id { get; set; }

    public string Name { get; set; } = null!;

    public virtual ICollection<Rental> Rentals { get; set; } = new List<Rental>();

    public override string ToString() => Name;
}
