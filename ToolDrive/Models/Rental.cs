using System;
using System.Collections.Generic;

namespace ToolDrive.Models;

public partial class Rental
{
    public int Id { get; set; }

    public int ClientId { get; set; }

    public int EquipmentId { get; set; }

    public DateOnly StartDate { get; set; }

    public DateOnly EndDate { get; set; }

    public decimal TotalCost { get; set; }

    public int StatusId { get; set; }

    public int? CreatedBy { get; set; }

    public DateTime? CreatedAt { get; set; }

    public virtual Client Client { get; set; } = null!;

    public virtual User? CreatedByNavigation { get; set; }

    public virtual Equipment Equipment { get; set; } = null!;

    public virtual RentalStatus Status { get; set; } = null!;
}
