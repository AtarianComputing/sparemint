# The few commands of DejaGnu that findutils' tests use, for tclsh alone.
#   tclsh dejagnu.tcl find|xargs|locate TEST.exp
# Prints PASS, FAIL or SKIP for every result; the test's log goes to dejagnu.log
lassign $argv tool test
set top [file dirname [file normalize [info script]]]
set base_dir [pwd]; set srcdir $top/$tool/testsuite; set subdir [file tail [file dirname $test]]
set verbose 0; set xfail 0; set failed 0
set logfile [open dejagnu.log w]
proc verbose args {}
proc send_log {text args} { puts -nonewline $::logfile $text }
proc send_user {text} { send_log $text }
proc clone_output {text} { send_log $text\n }
proc warning {text args} { send_log "warning: $text\n" }
proc note {text} { send_log "$text\n" }
proc transform {name} { return $name }
proc which {name} { if {[file exists $name]} { return $name }; return 0 }
proc program {name} { foreach d [concat /usr/bin /bin [glob -nocomplain /usr/libexec/find/*]] { if {[file exists $d/$name]} { return $d/$name } }; error "no $name here" }
proc findfile args { return [program [file tail [lindex $args 0]]] }
proc setup_xfail args { set ::xfail 1 }
proc result {what text} { puts "$what [lindex [split $text \n] 0]"; flush stdout; send_log "$what $text\n" }
proc pass {text} { result [expr {$::xfail ? "XPASS" : "PASS"}] $text; set ::xfail 0 }
proc fail {text} { if {$::xfail} { result XFAIL $text } else { result FAIL $text; set ::failed 1 }; set ::xfail 0 }
proc untested {text} { result SKIP $text }
proc unsupported {text} { result SKIP $text }
proc unresolved {text} { result FAIL $text }
proc load_lib args {}
proc spawn args { error "needs expect" }
proc isnative {} { return 1 }
proc ishost args { return 0 }
proc istarget args { return 0 }
set FTSFIND [program find]; set XARGS [program xargs]; set LOCATE [program locate]; set UPDATEDB [program updatedb]
file delete ../frcode; file link -symbolic ../frcode [program frcode]
close [open ../$tool.o w]	;# the tests look for the compiled source
source $srcdir/config/unix.exp
set stopped [catch {source $test} text]
if {$stopped && [string match "*needs expect*" $text]} {
	result SKIP "[file tail $test] needs expect"
} elseif {$stopped} {
	result FAIL "[file tail $test] stopped: $text"; set failed 1
}
close $logfile
exit $failed
