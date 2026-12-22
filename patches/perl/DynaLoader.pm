package DynaLoader;

# SpareMiNT: this perl has all its compiled modules linked in and can't load
# others at run time (MiNT has no shared libraries), so perl's own DynaLoader
# is not built. Modules that ask for it (Digest::SHA, Compress::Raw::Zlib,
# Time::HiRes, DB_File and others) find their built-in code through this one.

use strict;
our $VERSION = '1.42';

sub dl_load_flags { 0 }

sub bootstrap {
    my $module = $_[0];
    my $boot = "${module}::bootstrap";
    no strict 'refs';
    goto &$boot if defined &$boot;
    require Carp;
    Carp::croak("Can't load module $module: it has compiled code that is not"
        . " built into this perl, and MiNT can't load it at run time");
}

sub bootstrap_inherit {
    my $module = $_[0];
    no strict 'refs';
    no warnings 'once';
    local *isa = \@{"${module}::ISA"};
    our @isa;
    local @isa = (@isa, 'DynaLoader');
    &bootstrap;
}

1;
