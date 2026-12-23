// Joins loose triangles, then removes the least important edges until the shape would move by more than tol.
// Quadric error method (Garland and Heckbert 1997). gcc -O3 -shared -fPIC reduce.c -o reduce.so -lm
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef double Q[10];
typedef struct { double e; int a, b, sa, sb; double p[3]; } E;
static E *h; static int hn, hc;
static void push(E x) { if (hn == hc) { hc = hc ? 2 * hc : 65536; h = realloc(h, hc * sizeof(E)); } int i = hn++; while (i && h[(i - 1) / 2].e > x.e) { h[i] = h[(i - 1) / 2]; i = (i - 1) / 2; } h[i] = x; }
static E pop(void) { E r = h[0], x = h[--hn]; int i = 0; for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && h[c + 1].e < h[c].e) c++; if (h[c].e >= x.e) break; h[i] = h[c]; i = c; } if (hn) h[i] = x; return r; }
static void plane(Q q, const double *n, double d, double w) { double v[4] = {n[0], n[1], n[2], d}; int k = 0; for (int i = 0; i < 4; i++) for (int j = i; j < 4; j++) q[k++] += w * v[i] * v[j]; }
static double err(const double *q, const double *p) { double x = p[0], y = p[1], z = p[2]; return q[0]*x*x + 2*q[1]*x*y + 2*q[2]*x*z + 2*q[3]*x + q[4]*y*y + 2*q[5]*y*z + 2*q[6]*y + q[7]*z*z + 2*q[8]*z + q[9]; }
static int best(const double *q, double *p) { double a = q[0], b = q[1], c = q[2], d = q[4], e = q[5], f = q[7]; double A = d*f - e*e, B = c*e - b*f, C = b*e - c*d, det = a*A + b*B + c*C; double t = a + d + f; if (fabs(det) < 1e-4 * t * t * t) return 0;
  double x = -q[3], y = -q[6], z = -q[8]; p[0] = (A*x + B*y + C*z) / det; p[1] = (B*x + (a*f - c*c)*y + (b*c - a*e)*z) / det; p[2] = (C*x + (b*c - a*e)*y + (a*d - b*b)*z) / det; return 1; }
static void nrm(const double *a, const double *b, const double *c, double *n) { double u[3], v[3]; for (int i = 0; i < 3; i++) { u[i] = b[i] - a[i]; v[i] = c[i] - a[i]; } n[0] = u[1]*v[2] - u[2]*v[1]; n[1] = u[2]*v[0] - u[0]*v[2]; n[2] = u[0]*v[1] - u[1]*v[0]; }
typedef struct { int *t, n, c; } L;
static void add(L *l, int t) { if (l->n == l->c) { l->c = l->c ? 2 * l->c : 8; l->t = realloc(l->t, l->c * sizeof(int)); } l->t[l->n++] = t; }
static double (*V)[3]; static Q *q; static int *F, *stamp; static L *R;
static void cand(int a, int b) { E x; Q s; for (int i = 0; i < 10; i++) s[i] = q[a][i] + q[b][i]; double m[3], bp[3], be = 1e300, len = 0; for (int i = 0; i < 3; i++) len += pow(V[a][i] - V[b][i], 2);
  if (best(s, m)) { double d = 0; for (int i = 0; i < 3; i++) d += pow(m[i] - .5 * (V[a][i] + V[b][i]), 2); if (d < 4 * len) { be = err(s, m); memcpy(bp, m, 24); } }
  for (int k = 0; k < 3; k++) { for (int i = 0; i < 3; i++) m[i] = V[a][i] + (V[b][i] - V[a][i]) * k * .5; double e = err(s, m); if (e < be - 1e-12) { be = e; memcpy(bp, m, 24); } }
  x.e = fmax(0, be) + 1e-7 * len; x.a = a; x.b = b; x.sa = stamp[a]; x.sb = stamp[b]; memcpy(x.p, bp, 24); push(x); }
// v: nv*3 joined points, f: nt*3 indices, changed in place. Returns the number of triangles left.
int reduce(double *v, int nv, int *f, int nt, double tol) {
  V = (void *)v; F = f; q = calloc(nv, sizeof(Q)); stamp = calloc(nv, 4); R = calloc(nv, sizeof(L)); hn = 0; char *dead = calloc(nt, 1);
  for (int t = 0; t < nt; t++) for (int k = 0; k < 3; k++) add(&R[f[3*t+k]], t);
  for (int t = 0; t < nt; t++) { double n[3]; nrm(V[f[3*t]], V[f[3*t+1]], V[f[3*t+2]], n); double l = sqrt(n[0]*n[0] + n[1]*n[1] + n[2]*n[2]); if (l < 1e-9) { continue; } for (int i = 0; i < 3; i++) n[i] /= l; double d = -(n[0]*V[f[3*t]][0] + n[1]*V[f[3*t]][1] + n[2]*V[f[3*t]][2]); for (int k = 0; k < 3; k++) plane(q[f[3*t+k]], n, d, 1);
    for (int k = 0; k < 3; k++) { int a = f[3*t+k], b = f[3*t+(k+1)%3], c = 0; for (int i = 0; i < R[a].n; i++) { int s = R[a].t[i]; if (f[3*s] == b || f[3*s+1] == b || f[3*s+2] == b) c++; }
      if (c == 1) { double u[3], m[3]; for (int i = 0; i < 3; i++) u[i] = V[b][i] - V[a][i]; m[0] = u[1]*n[2] - u[2]*n[1]; m[1] = u[2]*n[0] - u[0]*n[2]; m[2] = u[0]*n[1] - u[1]*n[0]; double g = sqrt(m[0]*m[0] + m[1]*m[1] + m[2]*m[2]); if (g < 1e-9) continue; for (int i = 0; i < 3; i++) m[i] /= g; double e = -(m[0]*V[a][0] + m[1]*V[a][1] + m[2]*V[a][2]); plane(q[a], m, e, 1); plane(q[b], m, e, 1); } } }
  for (int t = 0; t < nt; t++) for (int k = 0; k < 3; k++) { int a = f[3*t+k], b = f[3*t+(k+1)%3]; int first = 1; for (int i = 0; i < R[a].n; i++) { int s = R[a].t[i]; if (s < t && (f[3*s] == b || f[3*s+1] == b || f[3*s+2] == b)) { first = 0; break; } } if (first) cand(a, b); }
  int left = nt; double lim = tol * tol;
  while (hn) { E x = pop(); if (x.e > lim) break; int a = x.a, b = x.b; if (stamp[a] != x.sa || stamp[b] != x.sb || stamp[a] < 0 || stamp[b] < 0) continue;
    int bad = 0; for (int w = 0; w < 2 && !bad; w++) { int s = w ? b : a, o = w ? a : b; for (int i = 0; i < R[s].n && !bad; i++) { int t = R[s].t[i]; if (dead[t]) continue; int *g = f + 3 * t; if (g[0] == o || g[1] == o || g[2] == o) continue; double n0[3], n1[3]; const double *c[3]; for (int k = 0; k < 3; k++) c[k] = V[g[k]]; nrm(c[0], c[1], c[2], n0); for (int k = 0; k < 3; k++) if (g[k] == s) c[k] = x.p; nrm(c[0], c[1], c[2], n1);
        double d = n0[0]*n1[0] + n0[1]*n1[1] + n0[2]*n1[2], l0 = sqrt(n0[0]*n0[0] + n0[1]*n0[1] + n0[2]*n0[2]), l1 = sqrt(n1[0]*n1[0] + n1[1]*n1[1] + n1[2]*n1[2]); if (l0 > 1e-9 && d < .35 * l0 * l1) bad = 1; } }
    if (bad) continue;
    memcpy(V[a], x.p, 24); for (int i = 0; i < 10; i++) q[a][i] += q[b][i]; stamp[a]++; stamp[b] = -1;
    for (int i = 0; i < R[b].n; i++) { int t = R[b].t[i]; if (dead[t]) continue; int *g = f + 3 * t; for (int k = 0; k < 3; k++) if (g[k] == b) g[k] = a; if (g[0] == g[1] || g[1] == g[2] || g[0] == g[2]) { dead[t] = 1; left--; } else add(&R[a], t); }
    int m = 0; for (int i = 0; i < R[a].n; i++) if (!dead[R[a].t[i]]) R[a].t[m++] = R[a].t[i]; R[a].n = m;
    for (int i = 0; i < m; i++) { int *g = f + 3 * R[a].t[i]; for (int k = 0; k < 3; k++) if (g[k] != a) { int s = g[k], dup = 0; for (int j = 0; j < i && !dup; j++) { int *w = f + 3 * R[a].t[j]; if (w[0] == s || w[1] == s || w[2] == s) dup = 1; } if (!dup) cand(a, s); } }
  }
  int o = 0; for (int t = 0; t < nt; t++) if (!dead[t]) { memmove(f + 3 * o, f + 3 * t, 12); o++; }
  for (int i = 0; i < nv; i++) free(R[i].t); free(R); free(q); free(stamp); free(dead); return o; }
