/* One line per character set, with checksums of its conversions: all inputs of
 * one and two bytes, all characters up to U+2FFFF, and the same with
 * substitutes (//TRANSLIT). Linked once with the small libiconv.a and once with the
 * complete one (lib/MULTILIB/full), the outputs may differ only in the sets that
 * were left out on purpose (UNAVAILABLE errno EINVAL).
 */
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <iconv.h>
static unsigned long h; static void add(const void *p, size_t n) { const unsigned char *c = p; while (n--) h = (h ^ *c++) * 16777619UL & 0xffffffffUL; }
static void one(iconv_t cd, char *in, size_t n) { char out[64], *o = out; size_t ol = sizeof out, r; int e; iconv(cd, 0, 0, 0, 0); errno = 0; r = iconv(cd, &in, &n, &o, &ol); e = r == (size_t)-1 ? (errno == EILSEQ ? 1 : errno == EINVAL ? 2 : 3) : 0; if (!e) iconv(cd, 0, 0, &o, &ol); add(out, o - out); { unsigned char x[3]; x[0] = e; x[1] = n; x[2] = e ? 0 : (unsigned char)r; add(x, 3); } }
static int sets; static int each(unsigned int cnt, const char *const *names, void *d) { unsigned int i; const char *n = names[0]; iconv_t a, b, t; char s[8], tl[80]; long u; (void)d; sets++;
  for (i = 0; i < cnt; i++) { a = iconv_open("UCS-4BE", names[i]); printf("%s%s", i ? "=" : "", names[i]); if (a == (iconv_t)-1) printf("(none)"); else iconv_close(a); }
  a = iconv_open("UCS-4BE", n); b = iconv_open(n, "UCS-4BE"); sprintf(tl, "%.60s//TRANSLIT", n); t = iconv_open(tl, "UCS-4BE");
  if (a == (iconv_t)-1 || b == (iconv_t)-1) { printf(" UNAVAILABLE errno %s\n", errno == EINVAL ? "EINVAL" : "other"); return 0; }
  h = 2166136261UL; for (u = 0; u < 256; u++) { s[0] = u; one(a, s, 1); } for (u = 0; u < 65536; u++) { s[0] = u >> 8; s[1] = u; one(a, s, 2); } printf(" in %08lx", h);
  h = 2166136261UL; for (u = 0; u < 0x30000; u++) { s[0] = 0; s[1] = u >> 16; s[2] = u >> 8; s[3] = u; one(b, s, 4); } printf(" out %08lx", h);
  h = 2166136261UL; for (u = 0; u < 0x30000; u++) { s[0] = 0; s[1] = u >> 16; s[2] = u >> 8; s[3] = u; one(t, s, 4); } printf(" translit %08lx\n", h); iconv_close(a); iconv_close(b); iconv_close(t); fflush(stdout); return 0; }
int main(void) { iconvlist(each, 0); printf("%d sets\n", sets); return 0; }
