#version 440
// Holographic earth: orthographic sphere sampled from an equirectangular texture,
// spun about a spin axis tilted 23.4 deg on screen and tipped toward the viewer.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float lon;      // spin, radians
    float tilt;     // axial lean on screen, radians (clockwise)
    float tip;      // view latitude, radians
    float px;       // sphere radius in pixels (for antialiasing)
};
layout(binding = 1) uniform sampler2D src;

const float PI = 3.14159265;

void main() {
    vec2 p = qt_TexCoord0 * 2.0 - 1.0;
    p.y = -p.y;
    float r = length(p);
    float aa = 1.5 / px;
    if (r > 1.0 + aa) { fragColor = vec4(0.0); return; }

    float z = sqrt(max(0.0, 1.0 - min(1.0, r * r)));
    vec3 n = vec3(p, z);
    // undo the on-screen lean (rotate about the view axis), then the tip toward the viewer
    float ct = cos(tilt), st = sin(tilt);
    n.xy = vec2(ct * n.x - st * n.y, st * n.x + ct * n.y);
    float cp = cos(tip), sp = sin(tip);
    n.yz = vec2(cp * n.y + sp * n.z, -sp * n.y + cp * n.z);

    float lat = asin(clamp(n.y, -1.0, 1.0));
    float lo = atan(n.x, n.z) + lon;
    vec2 uv = vec2(lo / (2.0 * PI), 0.5 - lat / PI);
    // seam-free filtering: take derivatives from whichever wrap of u is continuous here
    float u1 = fract(uv.x), u2 = fract(uv.x + 0.5) - 0.5;
    vec2 dx = vec2(abs(dFdx(u1)) < abs(dFdx(u2)) ? dFdx(u1) : dFdx(u2), dFdx(uv.y));
    vec2 dy = vec2(abs(dFdy(u1)) < abs(dFdy(u2)) ? dFdy(u1) : dFdy(u2), dFdy(uv.y));
    vec3 tex = textureGrad(src, vec2(u1, uv.y), dx, dy).rgb;

    float facing = 1.0 - z;                       // 0 at centre, 1 at the limb
    vec3 col = tex * (1.0 - 0.35 * facing);
    col += pow(facing, 2.2) * vec3(0.35, 0.85, 1.0);
    // soft specular glint upper-left
    vec3 L = normalize(vec3(-0.45, 0.55, 0.7));
    float spec = pow(max(0.0, dot(vec3(p, z), L)), 24.0);
    col += spec * vec3(0.55, 0.8, 1.0) * 0.35;
    col *= 1.15;

    float a = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, r);
    fragColor = vec4(col * a, a) * qt_Opacity;
}
