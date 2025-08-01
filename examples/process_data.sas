/* A sample SAS-style script to be run by the wrapper. */

DATA processed_data;
    SET sample_data;

    /* Create a new column based on salary */
    IF salary > 65000 THEN high_earner = 1;
    ELSE high_earner = 0;

    /* Rename a column for clarity */
    RENAME dept=department;

    KEEP id name department high_earner;
RUN;

/* Now run some procedures on the new dataset. */

PROC MEANS DATA=processed_data;
RUN;

PROC FREQ DATA=processed_data;
    TABLES department high_earner;
RUN;

PROC PRINT DATA=processed_data;
RUN;
