$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$test = Join-Path $root 'obj/OreVeinChecks'
New-Item -ItemType Directory -Force -Path $test | Out-Null
@'
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="../../Common/World/OreVeinPlanner.cs" />
    <Compile Include="../../Common/World/LostCityLayout.cs" />
  </ItemGroup>
</Project>
'@ | Set-Content -Encoding utf8 "$test/Checks.csproj"
@'
using TheLastTestament.Common.World;

static void Check(bool success)
{
    if (!success) throw new Exception("Invalid ore placement");
}

int total = 0;
foreach (var kind in Enum.GetValues<DepositKind>())
foreach (int width in new[] { 180, 4200, 6400, 8400 })
for (int seed = -50; seed < 50; seed++)
{
    bool Stone(int x, int y)
    {
        Check(x >= 20 && x < 20 + width && y >= 300 && y < 360);
        return (x < 75 || x > 100) && y != 326;
    }
    var veins = OreVeinPlanner.Plan(seed, kind, 20, 300, width, 60, 12, Stone);
    var repeat = OreVeinPlanner.Plan(seed, kind, 20, 300, width, 60, 12, Stone);
    Check(veins.Count == 12 && repeat.Count == 12);
    var occupied = new HashSet<OreCell>();
    for (int i = 0; i < veins.Count; i++)
    {
        var vein = veins[i];
        Check(vein.SequenceEqual(repeat[i]));
        var (min, max) = kind switch
        {
            DepositKind.Bloodshale => (5, 9),
            DepositKind.ChimingOre => (4, 7),
            _ => (4, 8)
        };
        Check(vein.Length >= min && vein.Length <= max);
        for (int k = 0; k < vein.Length; k++)
        {
            var c = vein[k];
            bool Adjacent(OreCell o) => Math.Abs(c.X-o.X) + Math.Abs(c.Y-o.Y) == 1;
            Check(Stone(c.X, c.Y) && !occupied.Any(Adjacent));
            Check(k == 0 || vein.Take(k).Any(Adjacent));
        }
        foreach (var c in vein) Check(occupied.Add(c));
        total++;
    }
}
int calls = 0;
Check(OreVeinPlanner.Plan(7, DepositKind.Saintbone, 0, 0, 30, 30, 200,
    (x, y) => { calls++; return false; }).Count == 0 && calls <= 64);
Check(OreVeinPlanner.Plan(1, DepositKind.Bloodshale, 0, 0, 2, 2, 3, (x, y) => true).Count == 0);
Console.WriteLine($"Passed: {total} veins, 1200 reproducibility cases, protected and undersized areas.");
'@ | Set-Content -Encoding utf8 "$test/Program.cs"
dotnet run --project "$test/Checks.csproj"
if ($LASTEXITCODE -ne 0) { throw 'Ore vein checks failed' }
