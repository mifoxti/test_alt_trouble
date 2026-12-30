using Microsoft.Xna.Framework;
using Terraria;
using Terraria.ModLoader;
using TheLastTestament.Common.Systems;

namespace TheLastTestament.Common.World;

/// <summary>Reports only the regions saved in this world. No teleportation or tile changes.</summary>
public sealed class RegionsCommand : ModCommand
{
    public override string Command => "tltregions";
    public override CommandType Type => CommandType.Chat | CommandType.Console;
    public override string Usage => "/tltregions";
    public override string Description => "Показать координаты областей The Last Testament в тайлах";

    public override void Action(CommandCaller caller, string input, string[] args)
    {
        if (BiomePlacementSystem.All.Count == 0)
            caller.Reply("В этом мире нет сохранённых областей The Last Testament.");
        foreach (var (kind, area) in BiomePlacementSystem.All)
        {
            string name = kind switch
            {
                RegionType.Grove => "Проклятая роща",
                RegionType.Garden => "Сад Плакальщиц",
                _ => "Безмолвные катакомбы"
            };
            bool inside = caller.CommandType == CommandType.Chat && area.Contains(caller.Player.Center.ToTileCoordinates());
            caller.Reply($"{(inside ? "► " : "")}{name}   X {area.Left}–{area.Right - 1}   Y {area.Top}–{area.Bottom - 1}   ΔX {area.Center.X - Main.spawnTileX:+#;-#;0}",
                inside ? Color.Gold : Color.White);
        }
    }
}
