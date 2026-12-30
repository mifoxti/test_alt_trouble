using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Terraria;
using Terraria.GameContent;
using Terraria.DataStructures;
using Terraria.GameContent.ItemDropRules;
using Terraria.ID;
using Terraria.ModLoader;
using Terraria.ModLoader.Utilities;
using TheLastTestament.Common.NPCs;

namespace TheLastTestament.Content.NPCs.CursedGrove;

public sealed class WitheredRootNPC : CursedGroveEnemyBase
{
    private const int Idle = 0;
    private const int Chase = 1;
    private const int DigDown = 2;
    private const int Burrow = 3;
    private const int EmergenceWarning = 4;
    private const int Emerge = 5;
    private const int BranchStrikeOne = 6;
    private const int StrikePause = 7;
    private const int BranchStrikeTwo = 8;
    private const int Vulnerable = 9;
    private const int Death = 10;

    private const int DeathDuration = 48;
    private const float AmbushDistance = 56f;
    private bool deathStarted;
    private Vector2 digOrigin;

    public override string Texture => "TheLastTestament/Content/NPCs/CursedGrove/Sprites/WitheredRoot";

    public override void SetStaticDefaults()
    {
        Main.npcFrameCount[Type] = 1;
    }

    public override void SetDefaults()
    {
        NPC.width = 48;
        NPC.height = 38;
        NPC.damage = 18;
        NPC.defense = 8;
        NPC.lifeMax = 80;
        NPC.knockBackResist = 0.55f;
        NPC.aiStyle = -1;
        NPC.noGravity = false;
        NPC.noTileCollide = false;
        NPC.HitSound = SoundID.NPCHit4;
        NPC.DeathSound = SoundID.NPCDeath4;
        NPC.value = 0f;
    }

    public override void ModifyNPCLoot(NPCLoot npcLoot)
    {
        npcLoot.Add(ItemDropRule.Common(ItemID.Wood, 1, 2, 4));
    }

    public override float SpawnChance(NPCSpawnInfo spawnInfo)
    {
        // Temporary first-playable placement until a dedicated Cursed Grove biome exists.
        return !Main.dayTime && spawnInfo.Player.ZoneForest
            ? SpawnCondition.OverworldNightMonster.Chance * 0.06f
            : 0f;
    }

    public override void OnSpawn(IEntitySource source)
    {
        if (IsAuthority)
        {
            NPC.ai[2] = Main.rand.NextBool() ? 1f : -1f;
            NPC.netUpdate = true;
        }
    }

    public override void AI()
    {
        if (State == Death)
        {
            UpdateDeath();
            return;
        }

        if (!TryAcquireTarget(420f))
        {
            if (State is DigDown or Burrow && digOrigin != Vector2.Zero)
            {
                NPC.Center = digOrigin;
                NPC.velocity = Vector2.Zero;
            }
            if (State != Idle)
                ChangeState(Idle);
            NPC.damage = 18;
            NPC.dontTakeDamage = false;
            UpdateIdle();
            return;
        }

        if (State is not (BranchStrikeOne or BranchStrikeTwo))
            FaceTarget();
        Player target = Main.player[NPC.target];

        switch (State)
        {
            case Idle:
                ChangeState(Chase);
                break;
            case Chase:
                UpdateChase(target);
                break;
            case DigDown:
                UpdateDigDown();
                break;
            case Burrow:
                UpdateBurrow(target);
                break;
            case EmergenceWarning:
                UpdateEmergenceWarning();
                break;
            case Emerge:
                UpdateEmerge();
                break;
            case BranchStrikeOne:
                UpdateStrike(BranchStrikeOne);
                break;
            case StrikePause:
                UpdateStrikePause();
                break;
            case BranchStrikeTwo:
                UpdateStrike(BranchStrikeTwo);
                break;
            case Vulnerable:
                UpdateVulnerable(target);
                break;
            default:
                ChangeState(Idle);
                break;
        }
    }

    private void UpdateIdle()
    {
        NPC.dontTakeDamage = false;
        NPC.alpha = 0;
        NPC.color = Color.White;
        NPC.noGravity = false;
        NPC.noTileCollide = false;
        NPC.damage = 18;
        int phase = StateTimer % 240;
        if (phase < 132)
        {
            NPC.velocity.X = NPC.ai[2] * 0.7f;
            if (NPC.collideX && IsAuthority)
                NPC.ai[2] *= -1f;
        }
        else if (phase < 180)
        {
            NPC.velocity.X *= 0.75f;
        }
        else
        {
            if (phase == 180)
                NPC.ai[2] *= -1f;
            NPC.velocity.X = NPC.ai[2] * 0.45f;
        }

        AdvanceStateTimer();
    }

    private void UpdateChase(Player target)
    {
        NPC.damage = 18;
        NPC.noGravity = false;
        NPC.noTileCollide = false;
        NPC.dontTakeDamage = false;
        NPC.velocity.X = NPC.direction * 1.8f;

        if (NPC.collideX)
            NPC.velocity.X = 0f;

        float distance = Vector2.Distance(NPC.Center, target.Center);
        if (distance <= 360f && Math.Abs(NPC.Center.Y - target.Center.Y) <= 100f)
        {
            NPC.ai[2] = target.Center.X >= NPC.Center.X ? 1f : -1f;
            digOrigin = NPC.Center;
            ChangeState(DigDown);
            NPC.damage = 0;
            NPC.velocity.X = 0f;
        }
    }

    private void UpdateDigDown()
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.noGravity = true;
        NPC.noTileCollide = true;
        NPC.velocity = new Vector2(0f, 1.1f);
        NPC.alpha = Math.Min(200, NPC.alpha + 12);
        SpawnGroundDust(0.25f);

        if (StateTimer >= 18)
            ChangeState(Burrow);
        else
            AdvanceStateTimer();
    }

    private void UpdateBurrow(Player target)
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.noGravity = true;
        NPC.noTileCollide = true;
        NPC.alpha = 200;

        Vector2 destination = target.Center + new Vector2(-NPC.ai[2] * AmbushDistance, 24f);
        Vector2 delta = destination - NPC.Center;
        NPC.velocity = delta.LengthSquared() > 1f ? delta.SafeNormalize(Vector2.UnitX) * 5f : Vector2.Zero;
        SpawnGroundDust(0.12f);

        if (delta.Length() < 24f || StateTimer >= 52)
        {
            NPC.velocity = Vector2.Zero;
            if (TryPlaceAtSurfaceNear(target))
                ChangeState(EmergenceWarning);
            else
                ChangeState(Idle);
        }
        else
        {
            AdvanceStateTimer();
        }
    }

    private void UpdateEmergenceWarning()
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.noGravity = true;
        NPC.noTileCollide = true;
        NPC.velocity = Vector2.Zero;
        NPC.alpha = 200;
        SpawnGroundDust(0.6f);

        if (StateTimer >= 30)
        {
            NPC.alpha = 0;
            NPC.noGravity = false;
            NPC.noTileCollide = false;
            NPC.velocity.Y = 0f;
            ChangeState(Emerge);
        }
        else
        {
            AdvanceStateTimer();
        }
    }

    private void UpdateEmerge()
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.noGravity = false;
        NPC.noTileCollide = false;
        NPC.velocity.X = 0f;
        if (StateTimer >= 60)
        {
            NPC.dontTakeDamage = false;
            ChangeState(Chase);
            return;
        }
        if (StateTimer >= 12 && NPC.collideY)
        {
            NPC.dontTakeDamage = false;
            ChangeState(BranchStrikeOne);
        }
        else
        {
            AdvanceStateTimer();
        }
    }

    private void UpdateStrike(int strikeState)
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.velocity.X *= 0.7f;
        int duration = StrikeDuration;
        if (StateTimer >= duration)
        {
            if (strikeState == BranchStrikeOne)
                ChangeState(StrikePause);
            else
                ChangeState(Vulnerable);
        }
        else
        {
            AdvanceStateTimer();
            if (StrikeActive)
                NPC.damage = NPC.defDamage;
        }
    }

    private void UpdateStrikePause()
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.velocity.X = 0f;
        if (StateTimer >= 16)
            ChangeState(BranchStrikeTwo);
        else
            AdvanceStateTimer();
    }

    private void UpdateVulnerable(Player target)
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = false;
        NPC.velocity.X = 0f;
        if (StateTimer >= 48)
        {
            if (Vector2.DistanceSquared(NPC.Center, target.Center) <= 420f * 420f)
                ChangeState(Chase);
            else
                ChangeState(Idle);
        }
        else
        {
            AdvanceStateTimer();
        }
    }

    private bool TryPlaceAtSurfaceNear(Player target)
    {
        int baseY = Math.Clamp((int)(target.Bottom.Y / 16f), 20, Main.maxTilesY - 20);
        for (int side = 0; side < 2; side++)
        {
            float offset = NPC.ai[2] * (side == 0 ? -AmbushDistance : AmbushDistance);
            int x = Math.Clamp((int)((target.Center.X + offset) / 16f), 10, Main.maxTilesX - 10);
            // Search outwards from the player's floor before considering other ledges.
            for (int i = 0; i <= 20; i++)
            {
                int y = baseY + (i % 2 == 0 ? i / 2 : -(i + 1) / 2);
                Vector2 feet = new(x * 16f + 8f, y * 16f);
                Vector2 corner = feet - new Vector2(NPC.width / 2f, NPC.height);
                if (!WorldGen.SolidTile(x, y) || Collision.SolidCollision(corner, NPC.width, NPC.height))
                    continue;

                NPC.Bottom = feet;
                FaceTarget();
                return true;
            }
        }

        // A tunnel is too narrow. Retreat to the last above-ground position.
        if (digOrigin != Vector2.Zero)
            NPC.Center = digOrigin;
        return false;
    }

    private int StrikeDuration => State == BranchStrikeOne ? 18 : 24;
    private float StrikeProgress => StateTimer / (float)StrikeDuration;
    private bool StrikeActive => State is (BranchStrikeOne or BranchStrikeTwo)
        && StrikeProgress is >= 0.35f and <= 0.8f && NPC.collideY;

    // The branch is part of the NPC. Both the drawing and contact test use its joints.
    private (Vector2 Start, Vector2 Elbow, Vector2 Tip) BranchJoints()
    {
        float swing = MathHelper.Clamp((StrikeProgress - 0.35f) / 0.45f, 0f, 1f);
        float angle = MathHelper.Lerp(-0.9f, 0.55f, swing);
        if (State == BranchStrikeTwo)
            angle = -angle;
        Vector2 start = NPC.Center + new Vector2(NPC.direction * 10f, -7f);
        Vector2 Offset(float a, float length) =>
            new Vector2(NPC.direction * MathF.Cos(a), MathF.Sin(a)) * length;
        Vector2 elbow = start + Offset(angle, 27f);
        return (start, elbow, elbow + Offset(angle + 0.35f, 25f));
    }

    public override bool ModifyCollisionData(Rectangle victimHitbox, ref int immunityCooldownSlot,
        ref MultipliableFloat damageMultiplier, ref Rectangle npcHitbox)
    {
        if (State is not (BranchStrikeOne or BranchStrikeTwo))
            return true;

        var (start, elbow, tip) = BranchJoints();
        float point = 0f;
        bool Touches(Vector2 a, Vector2 b) => Collision.CheckAABBvLineCollision(
            victimHitbox.TopLeft(), victimHitbox.Size(), a, b, 5f, ref point);
        bool hit = StrikeActive && (Touches(start, elbow) || Touches(elbow, tip))
            && Collision.CanHitLine(start, 1, 1, victimHitbox.Center.ToVector2(), 1, 1);
        npcHitbox = hit ? victimHitbox : Rectangle.Empty;
        return false;
    }

    private void SpawnGroundDust(float chance)
    {
        if (Main.rand.NextFloat() >= chance)
            return;

        int dust = Dust.NewDust(NPC.Bottom - new Vector2(10f, 6f), NPC.width + 20, 8, DustID.Dirt, Main.rand.NextFloat(-1.2f, 1.2f), -1.5f, 100, new Color(79, 57, 49), 1.1f);
        Main.dust[dust].noGravity = false;
    }

    private void UpdateDeath()
    {
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.noTileCollide = false;
        NPC.noGravity = false;
        NPC.velocity.X *= 0.6f;
        NPC.alpha = Math.Min(200, NPC.alpha + 3);
        NPC.color = Color.Lerp(Color.White, new Color(93, 67, 58), MathHelper.Clamp(StateTimer / (float)DeathDuration, 0f, 1f));

        if (Main.rand.NextBool(4))
        {
            int dust = Dust.NewDust(NPC.position, NPC.width, NPC.height, DustID.Dirt, Main.rand.NextFloat(-1.5f, 1.5f), Main.rand.NextFloat(-2f, 0f), 100, new Color(93, 67, 58), 1.3f);
            Main.dust[dust].noGravity = true;
        }

        if (StateTimer >= DeathDuration)
        {
            if (IsAuthority)
                NPC.StrikeInstantKill();
            return;
        }

        AdvanceStateTimer();
    }

    public override bool CheckDead()
    {
        if (deathStarted)
            return true;

        deathStarted = true;
        NPC.life = 1;
        NPC.damage = 0;
        NPC.dontTakeDamage = true;
        NPC.velocity = Vector2.Zero;
        NPC.alpha = 0;
        NPC.netUpdate = true;
        ChangeState(Death);
        return false;
    }

    public override void PostDraw(SpriteBatch spriteBatch, Vector2 screenPos, Color drawColor)
    {
        if (Main.dedServ)
            return;

        if (State is BranchStrikeOne or BranchStrikeTwo)
        {
            var (start, elbow, tip) = BranchJoints();
            start -= screenPos;
            elbow -= screenPos;
            tip -= screenPos;
            DrawPixelLine(spriteBatch, start, elbow, new Color(31, 23, 26), 5f);
            DrawPixelLine(spriteBatch, elbow, tip, new Color(31, 23, 26), 4f);
            DrawPixelLine(spriteBatch, start, elbow, new Color(112, 74, 59), 3f);
            DrawPixelLine(spriteBatch, elbow, tip, new Color(146, 93, 67), 2f);
        }

        if (State == EmergenceWarning)
        {
            Vector2 ground = NPC.Bottom - screenPos + new Vector2(0f, -2f);
            Color crack = new(83, 58, 51, 230);
            DrawPixelLine(spriteBatch, ground + new Vector2(-37f, 0f), ground + new Vector2(-12f, -1f), crack, 1.5f);
            DrawPixelLine(spriteBatch, ground + new Vector2(-12f, -1f), ground + new Vector2(-5f, 5f), crack, 1.5f);
            DrawPixelLine(spriteBatch, ground + new Vector2(37f, 0f), ground + new Vector2(11f, -1f), crack, 1.5f);
            DrawPixelLine(spriteBatch, ground + new Vector2(11f, -1f), ground + new Vector2(5f, 5f), crack, 1.5f);
        }

        if (State == Death && StateTimer >= 10)
        {
            Vector2 center = NPC.Center - screenPos;
            Color crack = new(38, 29, 28, Math.Min(220, StateTimer * 3));
            DrawPixelLine(spriteBatch, center + new Vector2(-11f, -12f), center + new Vector2(-3f, -4f), crack, 1.5f);
            DrawPixelLine(spriteBatch, center + new Vector2(-3f, -4f), center + new Vector2(-10f, 5f), crack, 1.5f);
            DrawPixelLine(spriteBatch, center + new Vector2(7f, -8f), center + new Vector2(2f, 1f), crack, 1.5f);
            DrawPixelLine(spriteBatch, center + new Vector2(2f, 1f), center + new Vector2(12f, 10f), crack, 1.5f);
        }
    }

    private static void DrawPixelLine(SpriteBatch spriteBatch, Vector2 start, Vector2 end, Color color, float thickness)
    {
        Texture2D pixel = TextureAssets.MagicPixel.Value;
        Vector2 delta = end - start;
        spriteBatch.Draw(pixel, start, null, color, delta.ToRotation(), new Vector2(0f, 0.5f),
            new Vector2(delta.Length(), thickness), SpriteEffects.None, 0f);
    }

    public override void HitEffect(NPC.HitInfo hit)
    {
        for (int i = 0; i < 3; i++)
        {
            int dust = Dust.NewDust(NPC.position, NPC.width, NPC.height, DustID.Dirt, hit.HitDirection * 1.2f, -1.2f, 120, new Color(93, 67, 58), 1f);
            Main.dust[dust].noGravity = true;
        }
    }

    public override void FindFrame(int frameHeight)
    {
        NPC.frame.Y = 0;
    }
}
