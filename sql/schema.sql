CREATE TABLE problems (
    problem_id      INTEGER PRIMARY KEY,
    file_name       TEXT NOT NULL UNIQUE,
    grid_size       TEXT NOT NULL,
    theoretical_min INTEGER NOT NULL
);

CREATE TABLE trials (
    trial_id        INTEGER PRIMARY KEY,
    problem_id      INTEGER NOT NULL,
    trial_no        INTEGER NOT NULL,
    clue_count      INTEGER NOT NULL,
    FOREIGN KEY (problem_id) REFERENCES problems(problem_id),
    UNIQUE (problem_id, trial_no)
);

