# Gates for the 99 % run (docs/prompt-99.md). All simulated, on G401 to G440, scored once.
A gate is met only when its check prints REACHED. Edit the numbers in results/oneside/around/table99.py only from a finished one-time test.

- [ ] G1: Ground floor walls: 99 % of the metres shown, at most 1 % drawn wrong
  CHECK: python3 results/oneside/around/table99.py check "Walls, ground"
  EXPECT: REACHED
- [ ] G2: Upper floor walls: the same
  CHECK: python3 results/oneside/around/table99.py check "Walls, upper"
  EXPECT: REACHED
- [ ] G3: Open and shut doorways: 99 % found
  CHECK: python3 results/oneside/around/table99.py check "Doorways"
  EXPECT: REACHED
- [ ] G4: Furniture: 99 % found, right place, size and type
  CHECK: python3 results/oneside/around/table99.py check "Furniture"
  EXPECT: REACHED
- [ ] G5: People: 99 % found, at most 1 false person in 100 houses
  CHECK: python3 results/oneside/around/table99.py check "People"
  EXPECT: REACHED
- [ ] G6: Cat or shoe called a person in at most 1 of 100 houses
  CHECK: python3 results/oneside/around/table99.py check "Cat"
  EXPECT: REACHED
- [ ] G7: The page shows best, middle and worst test villa next to the real one, looked at on 390 and 1440 px
  EVIDENCE:
- [ ] G8: The same numbers with clutter, antenna errors, blocked bands, damp, windows, neighbours, a moving radar and garden walls at 1.5 to 4 m (the generator of G401 and up has them all)
  EVIDENCE:
