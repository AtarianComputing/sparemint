/* procmail examines a system by running programs. These are the answers of MiNT,
   from "make" on MiNT in ARAnyM on 29 December 2026 (SpareMiNT 2). Changed:
   SENDMAIL, for a program such as msmtp or ssmtp; there was none. */

/* 65 moves in 64 steps of size 16384 when reallocing */
#define INEFFICIENTrealloc
#define NOpw_passwd
#define NOpw_class
#define NOpw_gecos
#define NOsetrgid
#define MAX_argc 163838 /* soft limit */
/* Your system's strstr() is 1.28 times FASTER than my C-routine */
#define UDP_protocolno 17
#define IP_localhost {127,0,0,1}
#ifndef MAILSPOOLDIR
#define MAILSPOOLDIR "/var/mail/"
#endif
#define SENDMAIL "/usr/sbin/sendmail"
#define DEFflagsendmail "-oi"
#define defPATH "PATH=$HOME/bin:/usr/local/bin:/bin:/usr/bin"
#define defSPATH "PATH=/usr/local/bin:/bin:/usr/bin"
#define PM_VERSION "3.24"
/* Hotwire LOCKINGTEST=111 */
/* Procmail will lock via: dotlocking, fcntl(), lockf(), flock() */
#define USElockf
#define USEflock
/* autoconf completed */
