// Which way water runs. Starts at the border of the map and climbs inland from the lowest place (priority flood, Barnes 2014),
// so every point knows its next point on the way out, lakes included. gcc -O3 -shared -fPIC flow.c -o flow.so -lm
#include <stdlib.h>
#include <math.h>
typedef struct { float z; int at, k; } P;                       // at: order of arrival, so that a flat lake is crossed on the shortest way
static P *h; static int hn;
static int less(P a, P b) { return a.z < b.z || (a.z == b.z && a.at < b.at); }
static void push(P x) { int i = hn++; while (i && less(x, h[(i - 1) / 2])) { h[i] = h[(i - 1) / 2]; i = (i - 1) / 2; } h[i] = x; }
static P pop(void) { P r = h[0], x = h[--hn]; int i = 0; for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && less(h[c + 1], h[c])) c++; if (!less(h[c], x)) break; h[i] = h[c]; i = c; } h[i] = x; return r; }
// z: heights with the water beds pressed down; to: next point or -1; area: how many points drain through here
void flood(const float *z, int n, int *to, float *area) {
  int N = n * n, t = 0, *order = malloc(N * sizeof(int)), m = 0; char *seen = calloc(N, 1); h = malloc((N + 1) * sizeof(P)); hn = 0;
  for (int i = 0; i < n; i++) { int e[4] = {i, i * n, i * n + n - 1, N - n + i}; for (int j = 0; j < 4; j++) if (!seen[e[j]]) { seen[e[j]] = 1; to[e[j]] = -1; push((P){z[e[j]], t++, e[j]}); } }
  static const int A[8] = {1, -1, 0, 0, 1, 1, -1, -1}, B[8] = {0, 0, 1, -1, 1, -1, 1, -1};
  while (hn) { P p = pop(); order[m++] = p.k; int a = p.k / n, b = p.k % n; for (int q = 0; q < 8; q++) { int c = a + A[q], d = b + B[q]; if (c < 0 || d < 0 || c >= n || d >= n) continue; int k = c * n + d; if (seen[k]) continue; seen[k] = 1; to[k] = p.k; push((P){z[k] > p.z ? z[k] : p.z, t++, k}); } }
  for (int i = 0; i < N; i++) area[i] = 1; while (m--) if (to[order[m]] >= 0) area[to[order[m]]] += area[order[m]];
  free(order); free(seen); free(h);
}
// for points of water: the way to the place that lies `steps` further down, in points, and how far the ground (g) drops on it
void ways(const int *to, const unsigned char *wet, const float *g, int n, int steps, float *dx, float *dy, float *drop) {
  for (int k = 0; k < n * n; k++) { dx[k] = dy[k] = drop[k] = 0; if (!wet[k]) continue; int q = k, s = 0; float len = 0; while (s < steps && to[q] >= 0) { int r = to[q]; len += (r / n != q / n && r % n != q % n) ? 1.414f : 1.f; q = r; s++; } if (!s) continue; dx[k] = q / n - k / n; dy[k] = q % n - k % n; drop[k] = fmaxf(0, g[k] - g[q]) / len; }
}
// distance to the nearest point that is not marked (two sweeps)
void inside(const unsigned char *m, int n, float *d) {
  for (int k = 0; k < n * n; k++) d[k] = m[k] ? 1e6f : 0;
#define T(c, e, w) if ((c) >= 0 && (e) >= 0 && (c) < n && (e) < n) { float v = d[(c) * n + (e)] + w; if (v < d[k]) d[k] = v; }
  for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) { int k = a * n + b; T(a - 1, b, 1) T(a, b - 1, 1) T(a - 1, b - 1, 1.414f) T(a - 1, b + 1, 1.414f) }
  for (int a = n - 1; a >= 0; a--) for (int b = n - 1; b >= 0; b--) { int k = a * n + b; T(a + 1, b, 1) T(a, b + 1, 1) T(a + 1, b + 1, 1.414f) T(a + 1, b - 1, 1.414f) }
}
// gives every connected water its own number (points up to 2 apart count as connected) and joins two waters by a piece of the way between them, only if they are not joined yet, shortest pieces first
static int *up; static int root(int a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; }
typedef struct { int k, len, a, b; } S; static int shorter(const void *a, const void *b) { return ((const S *)a)->len - ((const S *)b)->len; }
int bridges(const unsigned char *wet, const int *to, const float *area, float least, int n, unsigned char *line) {
  int N = n * n, m = 1, *lab = calloc(N, sizeof(int)), *st = malloc(N * sizeof(int)), cap = 1 << 16, c = 0, used = 0; S *s = malloc(cap * sizeof(S));
  for (int i = 0; i < N; i++) if (wet[i] && !lab[i]) { int h = 0; st[h++] = i; lab[i] = m; while (h) { int k = st[--h], a = k / n, b = k % n; for (int p = -2; p <= 2; p++) for (int q = -2; q <= 2; q++) { int e = a + p, f = b + q; if (e < 0 || f < 0 || e >= n || f >= n) continue; int r = e * n + f; if (wet[r] && !lab[r]) { lab[r] = m; st[h++] = r; } } } m++; }
  up = malloc(m * sizeof(int)); for (int i = 0; i < m; i++) up[i] = i;
  for (int i = 0; i < N; i++) if (wet[i] && to[i] >= 0 && !wet[to[i]] && area[to[i]] > least && c < cap) { int k = to[i], l = 0; while (k >= 0 && !wet[k]) { k = to[k]; l++; } if (k >= 0) s[c++] = (S){to[i], l, lab[i], lab[k]}; }
  qsort(s, c, sizeof(S), shorter);
  for (int i = 0; i < c; i++) { int a = root(s[i].a), b = root(s[i].b); if ((a == b && !(s[i].len <= 22 && area[s[i].k] > 18 * least)) || s[i].len > 220) continue; up[a] = b; used++; for (int k = s[i].k; k >= 0 && !wet[k]; k = to[k]) line[k] = 1; }
  free(lab); free(st); free(s); free(up); return used;
}
