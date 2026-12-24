# rpm 4.15 on the Atari doesn't know "? :" in expressions. They only ask
# whether this is the cross build, and for which compiler: here the answer is
# fixed.
/^%_isysroot /s/%{expr:.*/%{nil}/
/^%crossmint /s/%{expr:.*/%{nil}/
s/^ELF_CFLAGS=.*/ELF_CFLAGS="-ffunction-sections -fdata-sections" \\/
