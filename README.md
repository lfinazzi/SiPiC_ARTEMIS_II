LabOSat packages are APID = 2, CRC = 0 are valid packages

After removing 2 first columns, we have 97B (776b) per frame. Zero index column (after removing first two) is CRC and 4th index column is APID. Leandro said that LabOSat data starts in column labeled GNSS_CURRENT (column index number 16).

There are a total of 47 columns. Best to get the complete frame as a contiguous binary message and grab LabOSat frames like that.
