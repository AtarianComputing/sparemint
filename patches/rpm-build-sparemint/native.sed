# rpm 4.15 on the Atari doesn't know "? :" in expressions. They only ask
# whether this is the cross build, and for which compiler: here the answer is
# fixed.
/^%_isysroot /s/%{expr:.*/%{nil}/
/^%crossmint /s/%{expr:.*/%{nil}/
s/^ELF_CFLAGS=.*/ELF_CFLAGS="-ffunction-sections -fdata-sections" \\/
# The same answers of configure as in the cross build, where the tests of
# gnulib can't run. mbsinit() of mintlib is wrong (docs/mint-gaps.md); with a
# "no" here GNU patch doesn't link.
# The speed tests of strcasestr() and strstr() compute for seconds, and the
# system sometimes stands still while a program only computes.
/^export PKG_CONFIG_PATH=/s/^/export gl_cv_func_mbrtowc_incomplete_state=yes gl_cv_func_strcasestr_linear=no gl_cv_func_strstr_linear=yes \\\n/
