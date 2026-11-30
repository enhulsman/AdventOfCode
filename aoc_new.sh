#!/bin/bash
# Advent of Code - New Problem Setup Script
# Usage: aoc [<day> | <year> <day> [problem_name] | test | run]  (run `aoc help`)

# Determine AoC root from script location when sourced (bash or zsh)
if [ -n "${ZSH_VERSION:-}" ]; then
    eval '_AOC_SRC="${(%):-%x}"'
else
    _AOC_SRC="${BASH_SOURCE[0]}"
fi
_AOC_ROOT="$(cd "$(dirname "$_AOC_SRC")" && pwd)"
unset _AOC_SRC

_aoc_usage() {
    echo "Usage:"
    echo "    aoc                  # go to the AoC repo"
    echo "    aoc <day>            # set up <day> of the current year and cd into it"
    echo "    aoc <year> <day> [problem_name]"
    echo "    aoc test | aoc t     # run this day's solution on test.txt"
    echo "    aoc run  | aoc r     # run this day's solution on input.txt"
    echo ""
    echo "Examples:"
    echo "    aoc 1                         # current year, day 1"
    echo "    aoc 2024 3                    # Automatically fetch problem name"
    echo "    aoc 2024 3 TobogganTrajectory # Manually specify problem name"
}

# Print the nearest folder (this one or a parent) holding a solution.py
_aoc_day_dir() {
    local dir="$PWD"
    while [ -n "$dir" ] && [ "$dir" != "/" ]; do
        if [ -f "$dir/solution.py" ]; then
            echo "$dir"
            return 0
        fi
        dir="$(dirname "$dir")"
    done
    return 1
}

# Run the current day's solution from inside its folder; extra args go to it
_aoc_run() {
    local day_dir
    day_dir="$(_aoc_day_dir)" || {
        echo "❌ Not in a day folder (no solution.py here or in a parent folder)"
        return 1
    }
    (cd "$day_dir" && python3 solution.py "$@")
}

_aoc_is_number() {
    case "$1" in
        ''|*[!0-9]*) return 1 ;;
        *) return 0 ;;
    esac
}

aoc() {
    local aoc_root="$_AOC_ROOT"

    # If no arguments, just go to AoC root
    if [ $# -eq 0 ]; then
        cd "$aoc_root" || {
            echo "❌ Error: Could not change to AoC directory: $aoc_root"
            return 1
        }
        echo "📂 Now in: $(pwd)"
        return 0
    fi

    case "$1" in
        t|test) shift; _aoc_run test "$@"; return $? ;;
        r|run)  shift; _aoc_run "$@"; return $? ;;
    esac

    # A single number is a day of the current year
    if [ $# -eq 1 ] && _aoc_is_number "$1"; then
        set -- "$(date +%Y)" "$1"
    fi

    # Setting up a day needs a numeric year and day
    if [ $# -lt 2 ] || ! _aoc_is_number "$1" || ! _aoc_is_number "$2"; then
        _aoc_usage
        return 1
    fi

    # Change to AoC root directory
    cd "$aoc_root" || {
        echo "❌ Error: Could not change to AoC directory: $aoc_root"
        return 1
    }

    # Run the new_problem.py script and capture output
    local output
    output=$(python3 new_problem.py "$@" 2>&1)
    local exit_code=$?

    # Display the output
    echo "$output"

    # If successful, extract and navigate to the created directory
    if [ $exit_code -eq 0 ]; then
        # Extract the directory path from the output
        local problem_dir
        problem_dir=$(echo "$output" | grep "Created directory:" | sed 's/.*Created directory: //' | head -1)

        if [ -n "$problem_dir" ] && [ -d "$problem_dir" ]; then
            cd "$problem_dir" || {
                echo "❌ Error: Could not change to problem directory: $problem_dir"
                return 1
            }
            echo ""
            echo "📂 Now in: $(pwd)"
        else
            echo "⚠️  Could not determine problem directory"
            return 1
        fi
    else
        return $exit_code
    fi
}

# If script is sourced, export the function
# If executed directly, run the function
if [ "${BASH_SOURCE[0]}" = "${0}" ]; then
    aoc "$@"
fi
