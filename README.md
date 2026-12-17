# metra
metra converts a number between units of length, mass, temperature, volume and speed as you type, and shows the same value in every other unit of that kind in a table underneath.

Reference-style documentation follows.

## 1. Requirements and launch

| Item | Detail |
| --- | --- |
| Python | 3.8 or newer |
| Libraries | standard library only (tkinter, json) |
| Start | `python3 app.py` |
| Release file | `python3 metra.pyz` |

## 2. Categories and units

| Category | Units |
| --- | --- |
| Length | millimetre, centimetre, metre, kilometre, inch, foot, yard, mile |
| Mass | milligram, gram, kilogram, tonne, ounce, pound, stone |
| Temperature | Celsius, Fahrenheit, Kelvin |
| Volume | millilitre, litre, cubic metre, teaspoon (US), tablespoon (US), cup (US), pint (US), gallon (US), gallon (UK) |
| Speed | metre/second, kilometre/hour, mile/hour, knot, foot/second |

Money is not supported, since exchange rates need a live data source and the app never touches the network.

Imperial and US customary entries use their exact legal definitions (one inch is 0.0254 m, one pound is 0.45359237 kg, one US gallon is 3.785411784 L, one UK gallon is 4.54609 L). The stone is 14 pounds. The knot is one nautical mile (1852 m) per hour.

## 3. Operation

1. Pick a category in the drop-down.
2. Type a number in the large left-hand box. The result appears immediately in the box below it.
3. Choose the "from" unit beside the input and the "to" unit beside the result.
4. Read the table at the bottom for all other units.

Both a dot and a comma are accepted as the decimal separator, so `3,5` is the same as `3.5`. Scientific notation such as `1e3` is accepted. Negative numbers work, which matters for temperature.

### Output format

Results are shown to a maximum of eight decimal places with trailing zeros removed. Very large (1e12 and above) or very small (under 1e-6) numbers switch to scientific notation. Floating-point arithmetic is used, so for instance converting 0.1 + 0.2 style values can show tiny rounding differences at the last digit.

### Temperature

Temperature is not a simple multiplication, so it goes through Celsius: Fahrenheit is `(F - 32) * 5/9`, Kelvin is `C + 273.15`. Anything below absolute zero (-273.15 C, 0 K, -459.67 F) is rejected with a message rather than converted.

## 4. Shortcuts

| Keys | Effect |
| --- | --- |
| Ctrl+S | Swap the from and to units |
| Ctrl+C | Copy the result (only when the input box is not focused; inside it, normal text copy applies) |
| Ctrl+1 ... Ctrl+5 | Jump to Length, Mass, Volume, Speed, Temperature (the order of the drop-down) |
| Ctrl+Q | Quit and save preferences |

The category order in the drop-down is Length, Mass, Volume, Speed, Temperature, and the Ctrl+number keys follow it exactly.

## 5. Stored preferences

The category and the unit pair last used in each category are saved on exit:

- `~/.config/metra/prefs.json` (Linux, macOS)
- `%APPDATA%\metra\prefs.json` (Windows)

If the file is missing or unreadable the app starts on Length with metre and kilometre.

## 6. Error handling

| Input | Result |
| --- | --- |
| Empty box | Blank result, no message |
| `abc` | "Cannot convert: enter a number" |
| `nan`, `inf` | "Cannot convert: not a finite number" |
| 0 K or lower than absolute zero in any scale | "Cannot convert: below absolute zero" |

None of these close the window.

## Worked examples

- 26.2 miles to kilometres: pick Length, type 26.2, from mile to kilometre, result 42.164928 km.
- 350 degrees Fahrenheit to Celsius: Temperature, type 350, result 176.66666667.
- 1 US gallon in UK gallons: Volume, type 1, from gallon (US) to gallon (UK), result 0.83267384.
- 100 km/h in miles per hour: Speed, type 100, result 62.13711922.

## Design notes

Every non-temperature category stores a single factor per unit, the number of base units it contains. A conversion multiplies by the source factor and divides by the target factor, so adding a unit never requires pairwise formulas. The base units are the metre, kilogram, litre and metre per second. Because everything routes through one function, the large result and the table below it can never disagree.

Combo boxes are read-only, which avoids typing mistakes in unit names, and the result field is a label, so it cannot be edited by accident.


## 7. Known gaps

- No area, time, data size, pressure or energy categories.
- No history of recent conversions.
- No compound entry such as `5 ft 11 in`.
- Precision is that of a double, around 15 significant digits.
- The table lists every unit, with no way to hide those you never use.
- Unit names are in English only.

## 8. FAQ

**Is a US cup the same as a metric cup?** No. This app uses the US customary cup, 236.588 mL; a metric cup of 250 mL is not included.

**Why do pints differ from British pints?** Only the US pint is listed. The UK gallon is the single imperial volume unit provided.

**Is the knot nautical miles per hour?** Yes.

**Where do the numbers in the table come from?** The same conversion function as the main result, applied to each unit in turn.

**Can I add a unit?** Open `app.py` and add a line to the `UNITS` dictionary giving the number of base units (metres, kilograms, litres or metres per second) in one of the new unit. Temperature is handled separately in code.

## 9. Planned

Area and time categories, a history list, and a smaller layout that hides the table.

## 10. Licence

MIT, see LICENSE.
