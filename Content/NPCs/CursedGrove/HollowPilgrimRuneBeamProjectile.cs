using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Terraria;
using Terraria.GameContent;
using Terraria.ID;
using Terraria.ModLoader;

namespace TheLastTestament.Content.NPCs.CursedGrove;

public sealed class HollowPilgrimRuneBeamProjectile : ModProjectile
{
    internal const float MaxLength = 10 * 16f;
    internal const int Duration = 12;
    private const float BeamWidth = 8f;

    public override string Texture => "Terraria/Images/Projectile_0";

    public override void SetDefaults()
    {
        Projectile.width = 4;
        Projectile.height = 4;
        Projectile.hostile = true;
        Projectile.friendly = false;
        Projectile.penetrate = -1;
        Projectile.timeLeft = Duration;
        Projectile.tileCollide = false;
        Projectile.ignoreWater = true;
        Projectile.aiStyle = -1;
        Projectile.netImportant = true;
    }

    public override void AI()
    {
        int index = (int)Projectile.ai[1];
        if ((uint)index >= Main.maxNPCs || !Main.npc[index].active ||
            Main.npc[index].ModNPC is not HollowPilgrimNPC caster || !caster.CastingBeam)
        {
            // The projectile packet can arrive before the caster state on a client.
            Projectile.localAI[0] = 0f;
            if (Main.netMode != NetmodeID.MultiplayerClient)
                Projectile.Kill();
            return;
        }

        Projectile.Center = caster.RuneOrigin;
        Vector2 direction = Direction;
        float reach = MaxLength * MathHelper.Clamp((Duration + 1 - Projectile.timeLeft) / 5f, 0f, 1f);
        float length = 0f;
        while (length < reach)
        {
            float next = MathHelper.Min(length + 4f, reach);
            if (!Collision.CanHitLine(Projectile.Center, 1, 1, Projectile.Center + direction * next, 1, 1))
                break;
            length = next;
        }
        Projectile.localAI[0] = length;
    }

    public override bool? Colliding(Rectangle projHitbox, Rectangle targetHitbox)
    {
        if (EffectiveLength <= 0f)
            return false;
        float collisionPoint = 0f;
        Vector2 end = Projectile.Center + Direction * EffectiveLength;
        return Collision.CheckAABBvLineCollision(
            targetHitbox.TopLeft(),
            targetHitbox.Size(),
            Projectile.Center,
            end,
            BeamWidth,
            ref collisionPoint);
    }

    public override bool PreDraw(ref Color lightColor)
    {
        if (Main.dedServ || EffectiveLength <= 0f)
            return false;

        float fade = MathHelper.Clamp(Projectile.timeLeft / 8f, 0f, 1f);
        Texture2D pixel = TextureAssets.MagicPixel.Value;
        Vector2 start = Projectile.Center - Main.screenPosition;
        Vector2 end = start + Direction * EffectiveLength;
        DrawBeam(pixel, start, end, new Color(255, 121, 21, 0) * (fade * 0.28f), BeamWidth);
        DrawBeam(pixel, start, end, new Color(255, 183, 51, 0) * (fade * 0.60f), 3f);
        DrawBeam(pixel, start, end, new Color(255, 245, 180, 0) * fade, 1f);
        return false;
    }

    private Vector2 Direction => new((float)System.Math.Cos(Projectile.ai[0]), (float)System.Math.Sin(Projectile.ai[0]));
    private float EffectiveLength => Projectile.localAI[0];

    private void DrawBeam(Texture2D pixel, Vector2 start, Vector2 end, Color color, float thickness)
    {
        Vector2 delta = end - start;
        Main.spriteBatch.Draw(pixel, start, null, color, delta.ToRotation(), new Vector2(0f, 0.5f),
            new Vector2(delta.Length(), thickness), SpriteEffects.None, 0f);
    }
}
