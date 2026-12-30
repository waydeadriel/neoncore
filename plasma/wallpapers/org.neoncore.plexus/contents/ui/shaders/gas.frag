#version 440
// Flowing nebula: domain-warped fBm, tinted cyan -> violet -> magenta along the diagonal band.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float time;
    float aspect;
    float strength;
};

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    mat2 m = mat2(1.6, 1.2, -1.2, 1.6);
    for (int i = 0; i < 4; ++i) { v += a * noise(p); p = m * p; a *= 0.5; }
    return v;
}

void main() {
    vec2 uv = qt_TexCoord0;
    vec2 p = vec2(uv.x * aspect, uv.y) * 2.2;
    float t = time * 0.035;
    // two levels of domain warping make it curl and flow like smoke
    vec2 q = vec2(fbm(p + vec2(0.0, t)), fbm(p + vec2(5.2, 1.3) - t * 0.8));
    vec2 r = vec2(fbm(p + 3.0 * q + vec2(1.7, 9.2) + t * 0.6), fbm(p + 3.0 * q + vec2(8.3, 2.8) - t * 0.5));
    float f = fbm(p + 3.2 * r);

    // the band: same diagonal as the network (low-left to upper-right)
    float band = uv.y - (0.75 - 0.45 * uv.x);
    float mask = exp(-band * band / 0.05);
    mask = 0.25 + 0.75 * mask;

    vec3 cyan = vec3(0.0, 0.9, 1.0), violet = vec3(0.48, 0.36, 1.0), magenta = vec3(1.0, 0.17, 0.84);
    float h = clamp(uv.x + (q.x - 0.5) * 0.5, 0.0, 1.0);
    vec3 tint = h < 0.5 ? mix(cyan, violet, h * 2.0) : mix(violet, magenta, (h - 0.5) * 2.0);

    float dens = smoothstep(0.35, 0.95, f) * mask;
    dens *= 0.6 + 0.4 * length(q);                // brighter filaments where the flow folds
    float a = clamp(dens * strength, 0.0, 1.0);
    fragColor = vec4(tint * a, a) * qt_Opacity;   // premultiplied
}
