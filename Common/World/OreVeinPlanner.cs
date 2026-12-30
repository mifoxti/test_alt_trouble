using System;
using System.Collections.Generic;

namespace TheLastTestament.Common.World;

public enum DepositKind { Bloodshale, ChimingOre, Saintbone }

public readonly record struct OreCell(int X, int Y);

/// <summary>Plans one bounded patch of eligible rock without touching Terraria's tile array.</summary>
public static class OreVeinPlanner
{
    private static readonly OreCell[] Steps = { new(1, 0), new(-1, 0), new(0, 1), new(0, -1) };

    // Use a separate region/seed per chamber or biome. The caller's predicate excludes
    // non-stone tiles, reserved structures, previous patches and the world border.
    public static IReadOnlyList<OreCell[]> Plan(int seed, DepositKind kind,
        int left, int top, int width, int height, int requested, Func<int, int, bool> canReplace)
    {
        ArgumentNullException.ThrowIfNull(canReplace);
        ArgumentOutOfRangeException.ThrowIfNegative(requested);
        ArgumentOutOfRangeException.ThrowIfNegative(left);
        ArgumentOutOfRangeException.ThrowIfNegative(top);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(width);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(height);
        int right = checked(left + width);
        int bottom = checked(top + height);
        var (min, max) = kind switch
        {
            DepositKind.Bloodshale => (5, 9),
            DepositKind.ChimingOre => (4, 7),
            DepositKind.Saintbone => (4, 8),
            _ => throw new ArgumentOutOfRangeException(nameof(kind))
        };
        var random = new StableRandom(unchecked((uint)seed ^ (uint)(kind + 1) * 0x85ebca6bu));
        var result = new List<OreCell[]>();
        var reserved = new HashSet<OreCell>();
        var frontier = new List<OreCell>();
        var visited = new HashSet<OreCell>();
        var vein = new List<OreCell>(max);

        void Offer(OreCell cell)
        {
            if (cell.X >= left && cell.X < right && cell.Y >= top && cell.Y < bottom &&
                visited.Add(cell) && !reserved.Contains(cell) && canReplace(cell.X, cell.Y))
                frontier.Add(cell);
        }

        // Stop after repeated misses even in a fully protected region.
        for (int misses = 0; result.Count < requested && misses < 64; misses++)
        {
            frontier.Clear();
            vein.Clear();
            visited.Clear();
            Offer(new OreCell(random.Next(left, right), random.Next(top, bottom)));
            int size = random.Next(min, max + 1);
            while (frontier.Count > 0 && vein.Count < size)
            {
                int index = random.Next(0, frontier.Count);
                OreCell cell = frontier[index];
                frontier.RemoveAt(index);
                vein.Add(cell);
                foreach (OreCell step in Steps)
                    Offer(new OreCell(cell.X + step.X, cell.Y + step.Y));
            }

            if (vein.Count < min)
                continue;

            result.Add(vein.ToArray());
            misses = -1;
            foreach (OreCell cell in vein)
            {
                reserved.Add(cell);
                foreach (OreCell step in Steps)
                    reserved.Add(new OreCell(cell.X + step.X, cell.Y + step.Y));
            }
        }
        return result;
    }
}
