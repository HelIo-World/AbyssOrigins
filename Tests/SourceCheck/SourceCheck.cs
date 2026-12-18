using System;
using UnityEngine;

// A flat floor for the standalone motor test. The game uses a baked TrailGround.
public sealed class TrailGround {
    public static Vector3 Spawn => Vector3.zero;
    public float Clearance(float x, float z) => 3f - z;
    public float Height(float x, float z) => 0;
    public bool CanStand(Vector3 p) => Clearance(p.x, p.z) >= 0;
    public Vector2 Normal(Vector2 p) => Vector2.down;
}

static class SourceCheck {
    static void Expect(bool ok, string label) {
        if (!ok) throw new InvalidOperationException(label);
    }

    static void CheckTerrain() {
        var sites = Descent.Book;
        Expect(sites.Length == 27, "Unexpected landmark count");
        for (int i = 0; i < sites.Length; i++) {
            var site = sites[i];
            Expect(Descent.Closest(site.s) == i, site.english);
            Expect(Math.Abs(Descent.Depth(site.s) - site.depth) < .01f, "Depth: " + site.english);
        }
        for (int s = 0; s <= Descent.Length; s += Descent.Step) {
            Vector3 p = Descent.Surface(s);
            Expect(float.IsFinite(p.sqrMagnitude), "Non-finite surface at " + s);
            Expect(Math.Abs(Descent.At(p.x, p.z, s) - s) < .01f, "Wrong turn at " + s);
        }
        Console.WriteLine("Terrain: {0} landmarks, {1} samples, {2} to {3} m",
            sites.Length, Descent.Length / Descent.Step + 1, sites[0].depth, sites[Descent.End].depth);
    }

    static void CheckMotor(int fps) {
        var motor = new TrailMotor(new TrailGround());
        motor.Reset(Vector3.zero, 0);
        float dt = 1f / fps;
        for (int n = 0; n < fps; n++) motor.Step(Vector2.up, false, dt);
        float walk = motor.Velocity.magnitude;
        Expect(Math.Abs(walk - TrailMotor.WalkSpeed) < .001f, "Walk speed");
        for (int n = 0; n < fps / 2; n++) motor.Step(Vector2.up, true, dt);
        float run = motor.Velocity.magnitude;
        Expect(Math.Abs(run - TrailMotor.RunSpeed) < .001f, "Run speed");
        float release = motor.Position.z;
        for (int n = 0; n < fps; n++) motor.Step(Vector2.zero, false, dt);
        float coast = motor.Position.z - release;
        Expect(motor.Velocity.sqrMagnitude < 1e-6f && coast > 0 && coast < .16f, "Braking");
        for (int n = 0; n < fps; n++) motor.Step(Vector2.up, true, dt);
        Expect(motor.Position.z > 2.9f && motor.Position.z <= 3, "Overran bank");
        Console.WriteLine("{0,3} Hz  walk {1:F3} m/s  run {2:F3} m/s  coast {3:F3} m",
            fps, walk, run, coast);
    }

    public static void Main() {
        CheckTerrain();
        foreach (int fps in new[] { 15, 30, 60, 120 }) CheckMotor(fps);
    }
}
