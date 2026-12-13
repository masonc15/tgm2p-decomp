# Rank screen controller at 0x12fa8

The complete unit at 0x120c0 matches all 4,392 bytes and 13 function
entries. It includes the original 2,580 bytes of helpers, 1,236 bytes of
renderer and 576 bytes of controller. Only the controller adds coverage.
The historical renderer fixture still exercises the separate range proof
with its two mismatched neighbors.

## Two uses of 16

The [earlier capture](2026-10-10-controller-setup-round.md) left one
constant unidentified. In a fresh middle-pass trace of the 146-byte
mismatch, the record with value 17 links to program point 78, leaf 17,
symbol 172. That is the read of g_6060022 guarding f_149b4. The integer
mask 16 links to point 103, used by the button checks. The leaf number
changes with the initial local. The numeric button mask stays fixed.
Each diagnostic run reproduced the ordinary intermediate and register files.

## Three tied drawing constants

Initializing the timer and flag from the same short preserves the incoming
zero in R4 and the two input pointer slots. An inactive reference to the
second header immediately after the first pair of drawings changes the
partition order. Its narrowed value is a separate constant, 0x767c. No
instruction reads or stores it. The three drawing values still tie at
priority 12 and profit 5, now with 27 neighbors each. SHC assigns 134 to
R11, the frame pointer to R10 and 155 to R9. Removing the reference from
the final source changes 145 bytes starting at 0x12fd1.

Making the 360-frame test the alternative to the completed-state switch
restores R1 and R2 at the threshold. Separating the two conditionals
changes six bytes starting at 0x13028.

The caller passes zero to the medal loader. The loader overwrites its
argument registers without using their incoming values. The shared int
parameter models that call and preserves all 636 loader-unit bytes.
The original C declaration is unknown.

## Checks

The ordinary build links both complete objects. Run the native compiler
tests in test_rank_display_prefix and test_c_prefix with PREFIX_COMPILE_TESTS
enabled. They check the earlier range, both full units, every entry, and
negative cases for the state return, timeout, header and page coordinates.
