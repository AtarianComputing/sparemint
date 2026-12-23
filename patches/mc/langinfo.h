/* MiNT has no langinfo.h; libiconv knows the character set */
#include <localcharset.h>
#define CODESET 0
#define nl_langinfo(item) ((char *) locale_charset ())
