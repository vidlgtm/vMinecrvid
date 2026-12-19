// Project oriented cuboids. Each CUDA thread block owns one face.
#include <algorithm>
#include <cmath>
#ifdef __CUDACC__
#define F __device__
#else
#define F inline
#endif
using Pixel = unsigned long long;
struct V {
  float x, y, z;
  F V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  F V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  F V operator*(float a) const { return {x * a, y * a, z * a}; }
};
F float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
F V cross(V a, V b) {
  return {a.y * b.z - b.y * a.z, a.z * b.x - b.z * a.x, a.x * b.y - b.x * a.y};
}
F float sat(float x) { return fmaxf(0, fminf(1, x)); }
F V mix(V a, V b, float t) { return a + (b - a) * sat(t); }
F int col(float x) { return int(255 * sat(x / 255)); }
F Pixel rgb(V a) { return (col(a.x) << 16) | (col(a.y) << 8) | col(a.z); }
F float noise(int a, int b, int c) {
  unsigned n = unsigned(a) * 1327217885u + unsigned(b) * 312147u +
               unsigned(c) * 5341531u;
  n = (n ^ (n >> 13)) * 1274126177u;
  return float((n ^ (n >> 16)) & 255) / 255;
}
struct Cam {
  V eye, right, up, look, sky, fog, sun;
  float zoom;
};
struct Box {
  V p, d[3], color;
  float mat;
};
struct Frame {
  int w, h;
  Pixel *pixels;
  Cam cam;
  Pixel *shadow;
  bool ortho;
  F V light() { return {-.66f, .73f, .25f}; }
  F float sx(V v) { return (v.x + .90411f * v.y + 11) * 64; }
  F float sy(V v) { return (v.z - .34247f * v.y + 11) * 64; }
  F V ray(float x, float y) {
    return cam.look + (cam.right * (x - w * .5f) + cam.up * (h * .5f - y)) *
                          (1.f / (cam.zoom * h));
  }
  F void sky(int i) {
    float x = (i % w + .5f) / w, y = (i / w + .5f) / h;
    V r = ray(x * w, y * h);
    float t = r.y;
    float a = x - .24f, b = y - .165f;
    float d = sqrtf(a * a * w * w / (h * h) + b * b);
    V c = mix(cam.fog, cam.sky, sqrtf(sat(t * 2.6f + .09f)));
    c = mix(c, cam.sun, .9f * expf(-d * 5));
    if (fabsf(a) * w / h < .044f && fabsf(b) < .044f)
      c = cam.sun * 1.3f;
    pixels[i] = 0xffffffff00000000ull | rgb(c);
  }
  F void face(Box box, int id, int start, int step) {
    int k = id / 2;
    V n = box.d[k] * (id % 2 ? 1.f : -1.f), u = box.d[(k + 1) % 3],
      v = box.d[(k + 2) % 3], p = box.p + n - cam.eye;
    float zmax =
        dot(p, cam.look) + fabsf(dot(u, cam.look)) + fabsf(dot(v, cam.look));
    if (!ortho &&
        (fabsf(dot(p, cam.right)) - fabsf(dot(u, cam.right)) -
                 fabsf(dot(v, cam.right)) >
             zmax * w / (2 * h * cam.zoom) ||
         fabsf(dot(p, cam.up)) - fabsf(dot(u, cam.up)) - fabsf(dot(v, cam.up)) >
             zmax / (2 * cam.zoom)))
      return;
    if (ortho) {
      if (dot(n, light()) <= 0)
        return;
      V m = box.p + n;
      float l = sx(m), t = sy(m), a = sx(u) - 704, b = sy(u) - 704,
            c = sx(v) - 704, d = sy(v) - 704;
      float det = a * d - b * c;
      if (fabsf(det) < .001f)
        return;
      int x0 = int(fmaxf(0, l - fabsf(a) - fabsf(c))),
          x1 = int(fminf(1408, l + fabsf(a) + fabsf(c) + 1)),
          y0 = int(fmaxf(0, t - fabsf(b) - fabsf(d))),
          y1 = int(fminf(1408, t + fabsf(b) + fabsf(d) + 1));
      if (x1 <= x0 || y1 <= y0)
        return;
      for (int j = start; j < (x1 - x0) * (y1 - y0); j += step) {
        int x = x0 + j % (x1 - x0), y = y0 + j / (x1 - x0);
        float A = ((x + .5f - l) * d - (y + .5f - t) * c) / det,
              B = ((y + .5f - t) * a - (x + .5f - l) * b) / det;
        if (fabsf(A) > 1 || fabsf(B) > 1)
          continue;
        Pixel value = Pixel((m.y + A * u.y + B * v.y + 10) * 100000);
        int index = y * 1408 + x;
#ifdef __CUDACC__
        atomicMax(shadow + index, value);
#else
        if (shadow[index] < value)
          shadow[index] = value;
#endif
      }
      return;
    }
    float plane = dot(n, p);
    if (plane >= 0 ||
        dot(p, cam.look) + fabsf(dot(u, cam.look)) + fabsf(dot(v, cam.look)) <=
            .04f)
      return;
    float l = w, r = 0, t = h, b = 0;
    for (int i = 0; i < 4; i++) {
      V q = p + u * (i & 1 ? 1.f : -1.f) + v * (i & 2 ? 1.f : -1.f);
      float z = dot(q, cam.look);
      if (z <= .04f) {
        l = t = 0;
        r = w;
        b = h;
        break;
      }
      float f = h * cam.zoom / z;
      float x = w * .5f + dot(q, cam.right) * f,
            y = h * .5f - dot(q, cam.up) * f;
      l = fminf(l, x);
      r = fmaxf(r, x);
      t = fminf(t, y);
      b = fmaxf(b, y);
    }
    int x0 = int(fmaxf(0, l)), x1 = int(fminf(w, r + 1)), y0 = int(fmaxf(0, t)),
        y1 = int(fminf(h, b + 1));
    if (x0 >= x1 || y0 >= y1)
      return;
    float invU = 1 / dot(u, u), invV = 1 / dot(v, v);
    V nn = n * (1 / sqrtf(dot(n, n)));
    float light =
        .77f + .33f * nn.y + .32f * fmaxf(0, dot(nn, {-0.75f, .61f, .25f}));
    for (int j = start; j < (x1 - x0) * (y1 - y0); j += step) {
      int x = x0 + j % (x1 - x0), y = y0 + j / (x1 - x0), idx = y * w + x;
      V dir = ray(x + .5f, y + .5f);
      float z = plane / dot(dir, n);
      if (!(z > .05f && z < 180))
        continue;
      Pixel depth = Pixel(z * 1000000) << 32;
#ifndef __CUDACC__
      if (depth > pixels[idx])
        continue;
#endif
      V rel = dir * z - p;
      float a = dot(rel, u) * invU, bv = dot(rel, v) * invV;
      if (fabsf(a) > 1.00001f || fabsf(bv) > 1.00001f)
        continue;
      V pos = dir * z + cam.eye;
      float tex = 1;
      if (box.mat > 0) {
        int X = int(floorf(pos.x * 8)), Y = int(floorf(pos.y * 8)),
            Z = int(floorf(pos.z * 8));
        tex += (noise(X, Y, Z) - .5f) * box.mat +
               (noise(X >> 1, Y >> 1, Z >> 1) - .5f) * box.mat * .72f;
      }
      V c = box.color * (box.mat < 0 ? 1.16f : light * tex);
      if (box.mat >= 0 && nn.y < .5f)
        c = c + V{3, 7, 15};
      int X = int(sx(pos)), Y = int(sy(pos));
      if (X >= 0 && Y >= 0 && X < 1408 && Y < 1408 && box.mat >= 0 &&
          shadow[Y * 1408 + X] > Pixel((pos.y + 10.032f) * 100000))
        c = {c.x * .53f + 5, c.y * .64f + 6, c.z * .8f + 12};
      float fog = sat((z - 4) * .021f);
      c = mix(c, cam.fog, fog * .96f);
      Pixel value = depth | rgb(c);
#ifdef __CUDACC__
      atomicMin(pixels + idx, value);
#else
      pixels[idx] = value;
#endif
    }
  }
  F void finish(int i, unsigned char *out) {
    int x = i % w, y = i / w;
    float a = float(x) / w - .5f, b = float(y) / h - .5f;
    float gain = 1.04f - .37f * (a * a + b * b);
    Pixel c = pixels[i];
    for (int k = 0; k < 3; k++)
      out[3 * i + k] = col(((c >> (16 - k * 8)) & 255) * gain);
  }
};
#ifdef __CUDACC__
__global__ void background(Frame f) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < f.w * f.h)
    f.sky(i);
}
__global__ void draw(Frame f, Box *boxes) {
  f.face(boxes[blockIdx.x / 6], blockIdx.x % 6, threadIdx.x, blockDim.x);
}
__global__ void finish(Frame f, unsigned char *o) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < f.w * f.h)
    f.finish(i, o);
}
#define CHECK(x)                                                               \
  if ((x) != cudaSuccess)                                                      \
  return -1
#endif
extern "C" int render(int w, int h, Cam *cam, Box *boxes, int count,
                      unsigned char *out) {
  static Pixel *pixels = nullptr, *shadow = nullptr;
  int n = w * h;
#ifdef __CUDACC__
  static Box *gpu = nullptr;
  static unsigned char *buf = nullptr;
  if (count > 100000)
    return -2;
  if (!pixels) {
    CHECK(cudaMalloc(&shadow, 1408 * 1408 * sizeof(Pixel)));
    CHECK(cudaMalloc(&pixels, n * sizeof(Pixel)));
    CHECK(cudaMalloc(&gpu, 100000 * sizeof(Box)));
    CHECK(cudaMalloc(&buf, n * 3));
  }
  CHECK(cudaMemcpy(gpu, boxes, count * sizeof(Box), cudaMemcpyHostToDevice));
  CHECK(cudaMemset(shadow, 0, 1408 * 1408 * sizeof(Pixel)));
  Frame f{w, h, pixels, *cam, shadow, true};
  draw<<<count * 6, 128>>>(f, gpu);
  f.ortho = false;
  background<<<(n + 255) / 256, 256>>>(f);
  draw<<<count * 6, 128>>>(f, gpu);
  finish<<<(n + 255) / 256, 256>>>(f, buf);
  CHECK(cudaGetLastError());
  CHECK(cudaMemcpy(out, buf, n * 3, cudaMemcpyDeviceToHost));
#else
  if (!pixels)
    pixels = new Pixel[n];
  if (!shadow)
    shadow = new Pixel[1408 * 1408];
  std::fill(shadow, shadow + 1408 * 1408, 0);
  Frame f{w, h, pixels, *cam, shadow, true};
  for (int i = 0; i < count * 6; i++)
    f.face(boxes[i / 6], i % 6, 0, 1);
  f.ortho = false;
  for (int i = 0; i < n; i++)
    f.sky(i);
  for (int i = 0; i < count * 6; i++)
    f.face(boxes[i / 6], i % 6, 0, 1);
  for (int i = 0; i < n; i++)
    f.finish(i, out);
#endif
  return 0;
}
