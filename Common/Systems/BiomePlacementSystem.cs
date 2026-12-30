using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework;
using Terraria;
using Terraria.ID;
using Terraria.ModLoader;
using Terraria.ModLoader.IO;
using Terraria.WorldBuilding;
using TheLastTestament.Common.World;

namespace TheLastTestament.Common.Systems;

public enum RegionType : byte { Grove, Garden, Catacombs }

/// <summary>Save spatial regions in new worlds. No texture, tile or structure is installed by this pass.</summary>
public sealed class BiomePlacementSystem : ModSystem
{
    private const int MaxRegions = 10;
    private const string Key = "RegionsV1";
    private static readonly List<(RegionType Kind, Rectangle Bounds)> Regions = new();
    public static IReadOnlyList<(RegionType Kind, Rectangle Bounds)> All => Regions;
    public static bool HasGrove => Regions.Exists(r => r.Kind == RegionType.Grove);

    public static bool Contains(RegionType kind, int tileX, int tileY)
    {
        foreach (var region in Regions)
            if (region.Kind == kind && region.Bounds.Contains(tileX, tileY))
                return true;
        return false;
    }

    public override void ClearWorld() => Regions.Clear();

    public override void PostWorldGen()
    {
        Regions.Clear();
        int width = Main.maxTilesX;
        int spawn = Main.spawnTileX;
        if (width < 1000 || spawn < 1 || spawn >= width || GenVars.structures == null)
        {
            Mod.Logger.Warn("No valid spawn or structure map. Skipped biome placement.");
            return;
        }

        // Wait for final terrain, dungeon, spawn and chest positions. No guesses based on world centre.
        int seed = Main.ActiveWorldFileData.Seed;
        int scale = width >= 8000 ? 3 : width >= 6000 ? 2 : 1;
        PlaceSurface(RegionType.Grove, scale, seed, spawn);
        PlaceSurface(RegionType.Garden, scale == 3 ? 2 : 1, seed ^ 0x51fa0, spawn);
        PlaceCaves(scale + 1, seed);
        Mod.Logger.Info($"TLT map {width} {Main.maxTilesY} spawn {spawn} {Main.spawnTileY} seed {seed}");
        foreach (var (kind, area) in Regions)
            Mod.Logger.Info($"TLT region {kind} {area.X} {area.Y} {area.Width} {area.Height}");
    }

    private void PlaceSurface(RegionType kind, int count, int seed, int spawn)
    {
        var random = new StableRandom((uint)seed);
        var heights = new Dictionary<int, int>();
        for (int attempt = 0; count > 0 && attempt < 192; attempt++)
        {
            foreach (var choice in CursedGrovePlacementPlanner.Plan(Main.maxTilesX, spawn,
                         random.Next(1, int.MaxValue), 3))
            {
                int x = choice.CenterTileX;
                if (x < 430 || x >= Main.maxTilesX - 430)
                    continue;

                int half = kind == RegionType.Grove ? choice.HalfWidthTiles : choice.HalfWidthTiles / 2;
                int low = int.MaxValue, high = 0, last = 0;
                // Grow out from a viable centre. Stop before water, a cliff, or another biome.
                int minimum = kind == RegionType.Grove ? 30 : 20;
                if (attempt >= 48)
                    minimum -= 6;
                if (attempt >= 96)
                    minimum = kind == RegionType.Grove ? 16 : 12;
                int radius = 0;
                for (int d = 0; d <= half; d++)
                {
                    int a = Height(x - d);
                    int b = Height(x + d);
                    if (a == 0 || b == 0 || (d > 0 && (Math.Abs(a - last) > 5 || Math.Abs(b - Height(x + d - 1)) > 5)))
                        break;
                    int top = Math.Min(low, Math.Min(a, b)), bottom = Math.Max(high, Math.Max(a, b));
                    if (bottom - top > 32)
                        break;
                    low = top;
                    high = bottom;
                    last = a;
                    radius = d;
                }
                // A protected edge can often be avoided by shrinking the candidate in place.
                for (int r = radius; r >= minimum; r -= 2)
                {
                    if (r != radius)
                    {
                        low = high = Height(x);
                        for (int i = x - r; i <= x + r; i++)
                        {
                            low = Math.Min(low, Height(i));
                            high = Math.Max(high, Height(i));
                        }
                    }
                    var area = new Rectangle(x - r, low - 26, 2 * r + 1, high - low + 38);
                    int gap = attempt >= 96 ? 20 : attempt >= 48 ? 40 : 100;
                    if (Regions.Exists(other => area.Left < other.Bounds.Right + gap && area.Right + gap > other.Bounds.Left))
                        continue;
                    if (!Unprotected(area))
                        continue;
                    Regions.Add((kind, area));
                    if (--count == 0)
                        return;
                    break;
                }
            }
        }
        // The large candidate windows can exclude usable narrow clearings near spawn.
        // Probe the remaining columns once, respecting the same 220-tile minimum.
        int first = random.Next(0, Main.maxTilesX - 760);
        int halfWidth = kind == RegionType.Grove ? 16 : 12;
        for (int step = 0; count > 0 && step < Main.maxTilesX - 760; step += 2)
        {
            int x = 380 + (first + step) % (Main.maxTilesX - 760);
            if (Math.Abs(x - spawn) < 220 + halfWidth ||
                Regions.Exists(r => x + halfWidth + 18 >= r.Bounds.Left && x - halfWidth - 18 <= r.Bounds.Right))
                continue;
            int y = Height(x);
            if (y == 0)
                continue;
            int valid = 0;
            for (int i = x - halfWidth; i <= x + halfWidth; i++)
            {
                if (Math.Abs(Height(i) - y) <= 8)
                    valid++;
            }
            if (valid < 2 * halfWidth - 2)
                continue;
            var bounds = new Rectangle(x - halfWidth, y - 18, halfWidth * 2 + 1, 28);
            if (!Unprotected(bounds))
                continue;
            Regions.Add((kind, bounds));
            count--;
        }
        if (count > 0)
            Mod.Logger.Warn($"TLT skipped {count} {kind} region(s).");

        int Height(int column)
        {
            if (heights.TryGetValue(column, out int cached))
                return cached;
            int value = 0;
            for (int y = Math.Max(55, (int)GenVars.worldSurfaceLow - 12); y < Main.worldSurface + 8; y++)
            {
                Tile tile = Main.tile[column, y];
                if (tile.LiquidAmount > 0 && (tile.LiquidType != LiquidID.Water || Main.tile[column, y + 3].LiquidAmount > 0))
                    break;
                if (!tile.HasTile || tile.TileType == TileID.Trees || !Main.tileSolid[tile.TileType] || Main.tileSolidTop[tile.TileType])
                    continue;
                if (tile.TileType is TileID.Grass or TileID.Dirt or TileID.Stone or TileID.ClayBlock)
                    value = y;
                break;
            }
            return heights[column] = value;
        }
    }

    private void PlaceCaves(int count, int seed)
    {
        int start = (int)Main.rockLayer + 24;
        int end = Main.maxTilesY - 320;
        if (start >= end)
            return;
        var random = new StableRandom((uint)seed ^ 0xb01e551u);
        for (int attempt = 0; count > 0 && attempt < 2048; attempt++)
        {
            int x = random.Next(400, Main.maxTilesX - 400);
            int y = random.Next(start, end);
            var area = new Rectangle(x - 24, y - 10, 48, 20);
            if (Math.Abs(x - Main.spawnTileX) < 245 || Main.tile[x,y].HasTile ||
                Regions.Exists(r => r.Bounds.Intersects(new Rectangle(x - 96, y - 70, 192, 140))) ||
                !GenVars.structures.CanPlace(area, 3))
                continue;
            int stone = 0, air = 0;
            for (int i = area.Left; i < area.Right; i++)
            for (int j = area.Top; j < area.Bottom; j++)
            {
                Tile t = Main.tile[i, j];
                if (t.LiquidAmount != 0 || t.RedWire || t.BlueWire || t.GreenWire || t.YellowWire)
                    continue;
                if (!t.HasTile)
                    air++;
                else if (t.TileType is TileID.Stone or TileID.Dirt)
                    stone++;
            }
            if (stone < 200 || air < 120 || air + stone < area.Width * area.Height * 0.9)
                continue;
            Regions.Add((RegionType.Catacombs, area));
            count--;
        }
        if (count > 0)
            Mod.Logger.Warn($"TLT skipped {count} Catacombs region(s).");
    }

    private static bool Unprotected(Rectangle area)
    {
        // Test the structure map separately from the natural canopy/grass in this read-only zone.
        bool[] allowed = new bool[TileLoader.TileCount];
        Array.Fill(allowed, true);
        if (!GenVars.structures.CanPlace(area, allowed, 2))
            return false;
        foreach (var chest in Main.chest)
            if (chest != null && area.Contains(chest.x, chest.y))
                return false;
        return true;
    }

    public override void SaveWorldData(TagCompound tag)
    {
        var data = new List<TagCompound>();
        foreach (var (kind, r) in Regions)
            data.Add(new TagCompound { ["kind"] = (byte)kind, ["x"] = r.X, ["y"] = r.Y, ["w"] = r.Width, ["h"] = r.Height });
        tag[Key] = data;
    }

    private static void Add(byte kind, int x, int y, int w, int h)
    {
        if (Regions.Count < MaxRegions && kind <= (byte)RegionType.Catacombs &&
            w is > 0 and <= 301 && h is > 0 and <= 70 && x >= 0 && y >= 0 &&
            x <= Main.maxTilesX - w && y <= Main.maxTilesY - h)
            Regions.Add(((RegionType)kind, new Rectangle(x, y, w, h)));
    }

    public override void LoadWorldData(TagCompound tag)
    {
        Regions.Clear();
        foreach (var t in tag.GetList<TagCompound>(Key))
            Add(t.GetByte("kind"), t.GetInt("x"), t.GetInt("y"), t.GetInt("w"), t.GetInt("h"));
        Mod.Logger.Info($"TLT loaded {Regions.Count} region(s).");
    }

    public override void NetSend(BinaryWriter writer)
    {
        writer.Write((byte)Regions.Count);
        foreach (var (kind, r) in Regions)
        {
            writer.Write((byte)kind);
            writer.Write(r.X);
            writer.Write(r.Y);
            writer.Write(r.Width);
            writer.Write(r.Height);
        }
    }

    public override void NetReceive(BinaryReader reader)
    {
        Regions.Clear();
        int count = reader.ReadByte();
        for (int i = 0; i < count; i++)
            Add(reader.ReadByte(), reader.ReadInt32(), reader.ReadInt32(), reader.ReadInt32(), reader.ReadInt32());
    }
}
