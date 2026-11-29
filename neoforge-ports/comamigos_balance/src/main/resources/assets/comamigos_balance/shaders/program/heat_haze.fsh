#version 150

// Heartforge "Ar Escaldante": heat shimmer. The picture wobbles like air over hot stone: several rising wave
// trains (texture y = 0 is the bottom, so "- time" moves them up) crossing each other, stronger near the edges and
// the bottom of the view. A faint warm cast follows the distortion; at the meltdown the view also pulses red.

uniform sampler2D DiffuseSampler;
uniform vec2 InSize;
uniform float Strength;   // 0 = off .. ~3 at the worst level
uniform float HeatTime;   // seconds
uniform float Meltdown;   // 0 or 1

in vec2 texCoord;
in vec2 oneTexel;

out vec4 fragColor;

void main() {
    vec2 uv = texCoord;
    float t = HeatTime;

    // where the shimmer is strongest: the edges and the lower part of the screen (the ground radiates)
    vec2 c = (uv - 0.5) * vec2(InSize.x / InSize.y, 1.0);
    float edge = smoothstep(0.10, 0.85, length(c));
    float low = smoothstep(0.85, 0.0, uv.y);
    float mask = clamp(0.30 + 0.45 * edge + 0.40 * low, 0.0, 1.0);

    // rising, crossing wave trains (different frequencies so it never looks like a regular ripple)
    float w1 = sin(uv.y * 38.0 - t * 2.6 + sin(uv.x * 6.0 + t * 0.7) * 1.4);
    float w2 = sin(uv.y * 71.0 - t * 4.1 + uv.x * 9.0);
    float w3 = sin(uv.y * 23.0 - t * 1.7 - uv.x * 4.0);
    float dx = (w1 * 0.55 + w2 * 0.30 + w3 * 0.15);
    float dy = sin(uv.x * 27.0 + t * 1.9 + uv.y * 15.0) * 0.35;

    float s = Strength * mask;
    vec2 off = vec2(dx, dy) * s * 0.0035;
    vec3 col = texture(DiffuseSampler, uv + off).rgb;

    // faint warm cast where the air is hottest
    float warm = clamp(s * 0.18, 0.0, 0.35);
    col = mix(col, col * vec3(1.10, 0.94, 0.80) + vec3(0.05, 0.015, 0.0), warm);

    // meltdown: slow red pulse over everything
    if (Meltdown > 0.5) {
        float p = 0.10 + 0.07 * sin(t * 5.5);
        col = mix(col, vec3(0.55, 0.04, 0.02), p);
    }
    fragColor = vec4(col, 1.0);
}
