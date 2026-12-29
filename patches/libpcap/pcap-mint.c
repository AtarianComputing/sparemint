/*
 * pcap-mint.c: packet capture with FreeMiNT's packet filter, u:\dev\bpf0
 *
 * The kernel's interface (sys/sockets/inet4/bpf.c) is that of BSD from 1994
 * with ioctl numbers of its own. Each open() gives a filter of its own, a
 * read() returns one or more packets, and the buffer always has 8 KB. There
 * is no promiscuous mode.
 *
 * Only one capture at a time: when a filter is closed that wasn't opened last,
 * bpf_release() doesn't find it in its list ("&bpf->link" instead of
 * "&bpf2->link") and stops the machine. A lock keeps the second one out.
 *
 * Copyright (c) 2026 the SpareMiNT 2 project
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *
 *   1. Redistributions of source code must retain the above copyright
 *      notice, this list of conditions and the following disclaimer.
 *   2. Redistributions in binary form must reproduce the above copyright
 *      notice, this list of conditions and the following disclaimer in
 *      the documentation and/or other materials provided with the
 *      distribution.
 *
 * THIS SOFTWARE IS PROVIDED ``AS IS'' AND WITHOUT ANY EXPRESS OR IMPLIED
 * WARRANTIES, INCLUDING, WITHOUT LIMITATION, THE IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE.
 */

#include <config.h>

#include <sys/types.h>
#include <sys/time.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <net/if.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "pcap-int.h"

#define MINT_BPF	"/dev/bpf0"
#define MINT_LOCK	"/var/run/libpcap.lock"

/* sys/sockets/inet4/bpf.h of the kernel */
#define MB(n)		(('B' << 8) | (n))
#define MBIOCGBLEN	MB(1)
#define MBIOCSETF	MB(2)
#define MBIOCGDLT	MB(5)
#define MBIOCSETIF	MB(7)
#define MBIOCSRTIMEOUT	MB(8)
#define MBIOCGSTATS	MB(10)
#define MBPF_MAXINSNS	512
#define MBPF_ALIGN(x)	(((x) + 3) & ~3UL)

struct mint_bpf_hdr {
	bpf_int32	tv_sec;
	bpf_int32	tv_usec;
	bpf_u_int32	caplen;
	bpf_u_int32	datalen;
	u_short		hdrlen;
};

struct mint_bpf_stat {
	bpf_u_int32	recv;
	bpf_u_int32	drop;
};

struct pcap_mint {
	int	kernel_filter;	/* the kernel filters, not we */
	int	have_offset;
	long	offset;		/* seconds to add to the kernel's time */
	int	lock_fd;
};

static int captures;		/* in this program */

/*
 * The kernel starts with the time of day of TOS, which is local time. Find
 * out with the first packet by how many quarters of an hour that is off.
 */
static void
mint_find_offset(struct pcap_mint *pm, bpf_int32 sec)
{
	struct timeval now;
	long d;

	pm->have_offset = 1;
	pm->offset = 0;
	if (gettimeofday(&now, NULL) != 0)
		return;
	d = (long)now.tv_sec - (long)sec;
	pm->offset = (d >= 0 ? d + 450 : d - 450) / 900 * 900;
}

static int
pcap_read_mint(pcap_t *p, int cnt, pcap_handler callback, u_char *user)
{
	struct pcap_mint *pm = p->priv;
	struct mint_bpf_hdr h;
	struct pcap_pkthdr pkthdr;
	u_char *bp, *ep;
	ssize_t cc;
	int n = 0;

	if (p->break_loop) {
		p->break_loop = 0;
		return (PCAP_ERROR_BREAK);
	}

	cc = p->cc;
	if (cc == 0) {
		cc = read(p->fd, p->buffer, p->bufsize);
		if (cc < 0) {
			switch (errno) {
			case EINTR:
				if (p->break_loop) {
					p->break_loop = 0;
					return (PCAP_ERROR_BREAK);
				}
				return (0);
			case EAGAIN:
#if EWOULDBLOCK != EAGAIN
			case EWOULDBLOCK:
#endif
				return (0);	/* time limit */
			case ENXIO:
			case ENETDOWN:
				(void)snprintf(p->errbuf, PCAP_ERRBUF_SIZE,
				    "The interface went away");
				return (PCAP_ERROR);
			}
			pcapint_fmt_errmsg_for_errno(p->errbuf,
			    PCAP_ERRBUF_SIZE, errno, "read");
			return (PCAP_ERROR);
		}
		bp = p->buffer;
	} else
		bp = p->bp;

	if (PACKET_COUNT_IS_UNLIMITED(cnt))
		cnt = INT_MAX;

	for (ep = bp + cc; bp < ep; ) {
		if (p->break_loop) {
			p->bp = bp;
			p->cc = (int)(ep - bp);
			if (p->cc <= 0)
				p->cc = 0;
			if (n == 0) {
				p->break_loop = 0;
				return (PCAP_ERROR_BREAK);
			}
			return (n);
		}

		if ((size_t)(ep - bp) < sizeof(h))
			break;
		memcpy(&h, bp, sizeof(h));
		if (h.hdrlen < 18 || h.hdrlen > ep - bp ||
		    h.caplen > (bpf_u_int32)(ep - bp - h.hdrlen))
			break;

		if (pm->kernel_filter ||
		    pcapint_filter(p->fcode.bf_insns, p->fcode.bf_len, bp + h.hdrlen,
		    h.datalen, h.caplen)) {
			if (!pm->have_offset)
				mint_find_offset(pm, h.tv_sec);
			pkthdr.ts.tv_sec = h.tv_sec + pm->offset;
			pkthdr.ts.tv_usec = h.tv_usec;
			pkthdr.caplen = h.caplen;
			if (pkthdr.caplen > (bpf_u_int32)p->snapshot)
				pkthdr.caplen = (bpf_u_int32)p->snapshot;
			pkthdr.len = h.datalen;
			(*callback)(user, &pkthdr, bp + h.hdrlen);
			n++;
		}
		bp += MBPF_ALIGN(h.hdrlen + h.caplen);
		if (n >= cnt && bp < ep) {
			p->bp = bp;
			p->cc = (int)(ep - bp);
			return (n);
		}
	}
	p->cc = 0;
	return (n);
}

static int
pcap_inject_mint(pcap_t *p, const void *buf, int size)
{
	int ret = (int)write(p->fd, buf, size);

	if (ret == -1)
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    errno, "send");
	return (ret);
}

static int
pcap_setfilter_mint(pcap_t *p, struct bpf_program *fp)
{
	struct pcap_mint *pm = p->priv;

	/* a copy for us; this checks the program, too */
	if (pcapint_install_bpf_program(p, fp) < 0)
		return (-1);
	pm->kernel_filter = fp->bf_len <= MBPF_MAXINSNS &&
	    ioctl(p->fd, MBIOCSETF, fp) == 0;
	/* packets that came through the old filter */
	p->cc = 0;
	return (0);
}

static int
pcap_stats_mint(pcap_t *p, struct pcap_stat *ps)
{
	struct mint_bpf_stat s;

	if (ioctl(p->fd, MBIOCGSTATS, &s) < 0) {
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    errno, "BIOCGSTATS");
		return (PCAP_ERROR);
	}
	ps->ps_recv = s.recv;
	ps->ps_drop = s.drop;
	ps->ps_ifdrop = 0;
	return (0);
}

/*
 * Opens the lock and the packet filter. When a program is killed, the kernel
 * closes its descriptors from 0 on, so the filter gets the lower number: the
 * lock has to stay until it is closed.
 */
static int
mint_open(struct pcap_mint *pm)
{
	struct flock fl;
	int low, fd, err;

	if (captures > 0) {
		errno = EBUSY;
		return (-1);
	}
	low = open("/dev/null", O_RDONLY);
	pm->lock_fd = open(MINT_LOCK, O_RDWR | O_CREAT, 0600);
	err = errno;
	if (low >= 0)
		close(low);
	if (pm->lock_fd >= 0) {
		memset(&fl, 0, sizeof(fl));
		fl.l_type = F_WRLCK;
		fl.l_whence = SEEK_SET;
		if (fcntl(pm->lock_fd, F_SETLK, &fl) < 0 &&
		    (errno == EACCES || errno == EAGAIN || errno == ELOCKED)) {
			close(pm->lock_fd);
			pm->lock_fd = -1;
			errno = EBUSY;
			return (-1);
		}
		(void)fcntl(pm->lock_fd, F_SETFD, FD_CLOEXEC);
	} else if (err == EACCES || err == EPERM) {
		errno = EACCES;
		return (-1);
	}
	fd = open(MINT_BPF, O_RDWR);
	if (fd < 0) {
		err = errno;
		if (pm->lock_fd >= 0)
			close(pm->lock_fd);
		pm->lock_fd = -1;
		errno = err;
		return (-1);
	}
	captures++;
	return (fd);
}

static void
pcap_cleanup_mint(pcap_t *p)
{
	struct pcap_mint *pm = p->priv;
	int was_open = p->fd >= 0;

	pcapint_cleanup_live_common(p);
	if (was_open) {
		captures--;
		if (pm->lock_fd >= 0)
			close(pm->lock_fd);
		pm->lock_fd = -1;
	}
}

static int
pcap_activate_mint(pcap_t *p)
{
	struct pcap_mint *pm = p->priv;
	struct ifreq ifr;
	long v;
	int err;

	if (p->opt.rfmon)
		return (PCAP_ERROR_RFMON_NOTSUP);

	if (p->snapshot <= 0 || p->snapshot > MAXIMUM_SNAPLEN)
		p->snapshot = MAXIMUM_SNAPLEN;

	p->fd = mint_open(pm);
	if (p->fd < 0) {
		err = errno;
		if (err == EACCES || err == EPERM) {
			(void)snprintf(p->errbuf, PCAP_ERRBUF_SIZE,
			    "Only root can open " MINT_BPF);
			return (PCAP_ERROR_PERM_DENIED);
		}
		if (err == EBUSY) {
			(void)snprintf(p->errbuf, PCAP_ERRBUF_SIZE,
			    "Another program reads packets. FreeMiNT can only do that once at a time");
			return (PCAP_ERROR);
		}
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    err, MINT_BPF " (is inet4.xdd loaded?)");
		return (PCAP_ERROR);
	}

	if (ioctl(p->fd, MBIOCGBLEN, &v) < 0)
		v = 8 * 1024;
	p->bufsize = (int)v;
	p->buffer = malloc(p->bufsize);
	if (p->buffer == NULL) {
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    errno, "malloc");
		goto bad;
	}

	memset(&ifr, 0, sizeof(ifr));
	if (pcapint_strlcpy(ifr.ifr_name, p->opt.device,
	    sizeof(ifr.ifr_name)) >= sizeof(ifr.ifr_name)) {
		p->errbuf[0] = '\0';
		pcap_cleanup_mint(p);
		return (PCAP_ERROR_NO_SUCH_DEVICE);
	}
	if (ioctl(p->fd, MBIOCSETIF, &ifr) < 0) {
		err = errno;
		if (err == ENOENT || err == ENXIO) {
			p->errbuf[0] = '\0';
			pcap_cleanup_mint(p);
			return (PCAP_ERROR_NO_SUCH_DEVICE);
		}
		if (err == ENETDOWN) {
			pcap_cleanup_mint(p);
			return (PCAP_ERROR_IFACE_NOT_UP);
		}
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    err, "BIOCSETIF: %s", p->opt.device);
		goto bad;
	}

	if (ioctl(p->fd, MBIOCGDLT, &v) < 0) {
		pcapint_fmt_errmsg_for_errno(p->errbuf, PCAP_ERRBUF_SIZE,
		    errno, "BIOCGDLT");
		goto bad;
	}
	/* SLIP and PLIP packets start with the IP header here */
	if (v == DLT_SLIP)
		v = DLT_RAW;
	p->linktype = (int)v;

	v = p->opt.immediate ? 20 : p->opt.timeout;
	if (v > 0)
		(void)ioctl(p->fd, MBIOCSRTIMEOUT, &v);

	pm->kernel_filter = 0;
	pm->have_offset = 0;
	p->offset = 0;
	p->cc = 0;
	p->selectable_fd = p->fd;

	p->read_op = pcap_read_mint;
	p->inject_op = pcap_inject_mint;
	p->setfilter_op = pcap_setfilter_mint;
	p->setdirection_op = NULL;	/* the kernel doesn't tell */
	p->set_datalink_op = NULL;
	p->getnonblock_op = pcapint_getnonblock_fd;
	p->setnonblock_op = pcapint_setnonblock_fd;
	p->stats_op = pcap_stats_mint;
	p->cleanup_op = pcap_cleanup_mint;

	return (p->opt.promisc ? PCAP_WARNING_PROMISC_NOTSUP : 0);

bad:
	pcap_cleanup_mint(p);
	return (PCAP_ERROR);
}

pcap_t *
pcapint_create_interface(const char *device _U_, char *ebuf)
{
	pcap_t *p = PCAP_CREATE_COMMON(ebuf, struct pcap_mint);

	if (p != NULL)
		p->activate_op = pcap_activate_mint;
	return (p);
}

static int
can_be_bound(const char *name _U_)
{
	return (1);
}

static int
get_if_flags(const char *name _U_, bpf_u_int32 *flags, char *errbuf _U_)
{
	if (*flags & PCAP_IF_LOOPBACK)
		*flags |= PCAP_IF_CONNECTION_STATUS_NOT_APPLICABLE;
	return (0);
}

int
pcapint_platform_finddevs(pcap_if_list_t *devlistp, char *errbuf)
{
	return (pcapint_findalldevs_interfaces(devlistp, errbuf, can_be_bound,
	    get_if_flags));
}

const char *
pcap_lib_version(void)
{
	return (PCAP_VERSION_STRING " (with FreeMiNT's bpf)");
}
