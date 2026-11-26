#!/usr/bin/env bash
#
# audit-performance.sh - Static code analysis for Next.js and React performance anti-patterns
#

set -eo pipefail

TARGET_DIR="."
STRICT_MODE=false

for arg in "$@"; do
  case "$arg" in
    --strict)
      STRICT_MODE=true
      ;;
    *)
      TARGET_DIR="$arg"
      ;;
  esac
done

echo "=========================================================="
echo " 🚀 Next.js & React Performance Static Audit"
echo " Target Directory: $TARGET_DIR"
echo " Strict Mode:      $STRICT_MODE"
echo "=========================================================="

WARNINGS=0
CRITICAL_COUNT=0

check_pattern() {
    local title="$1"
    local pattern="$2"
    local ext="$3"
    local advice="$4"
    local severity="${5:-MEDIUM}"

    echo ""
    echo "🔍 Checking: $title"
    
    local MATCHES
    # Run ripgrep if available, else fallback to grep
    if command -v rg >/dev/null 2>&1; then
        local rg_args=()
        if [[ "$ext" == */* ]]; then
            rg_args+=(--glob "$ext")
            if [[ "$ext" != \*\*/* ]]; then
                rg_args+=(--glob "**/$ext")
            fi
        elif [[ "$ext" == *.* ]]; then
            rg_args+=(--glob "$ext")
        else
            rg_args+=(--glob "*.$ext")
        fi
        MATCHES=$(rg -n "${rg_args[@]}" "$pattern" "$TARGET_DIR" 2>/dev/null || true)
    else
        local include_args=()
        local clean_ext="${ext##*/}"
        clean_ext="${clean_ext#\*.}"
        if [[ "$clean_ext" == \{*\} ]]; then
            local inner="${clean_ext:1:${#clean_ext}-2}"
            local exts=()
            IFS=',' read -ra exts <<< "$inner"
            for e in "${exts[@]}"; do
                if [[ "$e" == *.* ]]; then
                    include_args+=(--include="$e")
                else
                    include_args+=(--include="*.$e")
                fi
            done
        else
            if [[ "$clean_ext" == *.* ]]; then
                include_args+=(--include="$clean_ext")
            else
                include_args+=(--include="*.$clean_ext")
            fi
        fi
        MATCHES=$(grep -rn "${include_args[@]}" -E "$pattern" "$TARGET_DIR" 2>/dev/null || true)
        if [ -n "$MATCHES" ] && [[ "$ext" == */* ]]; then
            local dir_prefix="${ext%%/**}"
            if [ "$dir_prefix" = "$ext" ]; then
                dir_prefix="${ext%/*}"
            fi
            dir_prefix="${dir_prefix#\*\*/}"
            local dir_prefix_re="${dir_prefix//./\\.}"
            dir_prefix_re="${dir_prefix_re//\//[/\\]}"
            MATCHES=$(printf '%s\n' "$MATCHES" | grep -E "(^|([A-Za-z]:)?[^:]*[/\\])${dir_prefix_re}[/\\][^:]*:[0-9]+:" || true)
        fi
    fi

    if [ -n "$MATCHES" ]; then
        local COUNT
        COUNT=$(echo "$MATCHES" | wc -l | tr -d ' ')
        echo "⚠️  Found $COUNT occurrences ($severity):"
        echo "$MATCHES" | head -n 5
        if [ "$COUNT" -gt 5 ]; then
            echo "   ... and $((COUNT - 5)) more."
        fi
        echo "💡 Advice: $advice"
        WARNINGS=$((WARNINGS + 1))
        if [ "$severity" = "CRITICAL" ]; then
            CRITICAL_COUNT=$((CRITICAL_COUNT + COUNT))
        fi
    else
        echo "✅ None found."
    fi
}

# 1. Barrel icon and utility imports (bloats bundle size)
check_pattern "Icon & Utility Barrel Imports (lucide-react, @tabler, @heroicons, lodash)" \
    "from ['\"](lucide-react|@tabler/icons-react|@heroicons/react|lodash)['\"]" \
    "{ts,tsx,js,jsx}" \
    "Import directly from subpaths (e.g., 'lucide-react/dist/esm/icons/search', 'lodash/debounce') or configure optimizePackageImports in next.config to allow tree-shaking." \
    "CRITICAL"

# 2. Standard <img> tag usage in Next.js projects
check_pattern "Standard <img> tags instead of next/image" \
    "<img\s" \
    "{tsx,jsx}" \
    "Use Next.js <Image /> component for automatic format conversion (WebP/AVIF), sizing, and lazy loading." \
    "HIGH"

# 3. Sequential await inside loops
check_pattern "Sequential await inside loops" \
    "for\s*\(.*\)\s*\{[^}]*await\s+" \
    "{ts,tsx,js,jsx}" \
    "Replace sequential awaits with Promise.all() for concurrent network I/O." \
    "CRITICAL"

# 4. 'use client' on page or layout files (CSR Anti-pattern: violates leaf-node rule)
check_pattern "'use client' directive in page or layout files" \
    "['\"]use client['\"]" \
    "{page.tsx,page.jsx,layout.tsx,layout.jsx}" \
    "Do NOT turn entire pages/layouts into Client Components. Keep pages as Server Components (RSC) and push 'use client' to leaf buttons/inputs." \
    "CRITICAL"

# 5. useEffect used for data fetching (Network Waterfall Anti-pattern)
check_pattern "useEffect used for data fetching (fetch/axios)" \
    "useEffect\([^)]*(fetch\(|axios\.)" \
    "{ts,tsx,js,jsx}" \
    "Do not fetch data inside useEffect. In Next.js, fetch directly in async Server Components or use Server Actions." \
    "CRITICAL"

# 6. useEffect used for derived state
check_pattern "useEffect with setState (Derived State Anti-pattern)" \
    "useEffect\([^)]*set[A-Z]" \
    "{ts,tsx,js,jsx}" \
    "Derive state directly during render or wrap in useMemo() instead of triggering extra renders via useEffect." \
    "HIGH"

# 7. General useEffect audit count
check_pattern "Any useEffect usage (Verify against 'Goodbye useEffect' doctrine)" \
    "\buseEffect\(" \
    "{ts,tsx,js,jsx}" \
    "Audit all useEffect usages: 95% can be replaced by render computations, event handlers, or Server Components." \
    "MEDIUM"

# 8. Missing passive scroll listeners
check_pattern "Scroll event listener without passive flag" \
    "addEventListener\(['\"](scroll|touchstart|touchmove)['\"][^,)]+\)" \
    "{ts,tsx,js,jsx}" \
    "Pass { passive: true } to prevent blocking the main thread during scrolling interactions." \
    "LOW"

# 9. TypeScript 'as any' assertions
check_pattern "TypeScript 'as any' bypass" \
    "as\s+any\b" \
    "{ts,tsx}" \
    "Eliminate 'as any'. Use 'unknown', runtime schemas (Zod), or proper type narrowing." \
    "CRITICAL"

# 10. Optional-field bag state anti-pattern
check_pattern "Contradictory state bags (loading + error?)" \
    "loading:\s*boolean;[\s\n]*error\?:" \
    "{ts,tsx}" \
    "Model state with a discriminated union (status: 'loading' | 'error' | 'success') so impossible states cannot exist." \
    "HIGH"

# 11. Direct DB queries in UI components (Separation of Concerns violation)
check_pattern "Direct database queries inside UI components" \
    "(prisma|db)\.[a-zA-Z]+\.(find|create|update|delete|query)" \
    "components/**/*.{tsx,jsx}" \
    "Separate concerns: extract database queries into dedicated Data Access Layer modules (e.g. lib/services/ or lib/dal/) instead of querying inside UI components." \
    "CRITICAL"

# 12. Next.js 15: Deprecated sync params in page/route
check_pattern "Deprecated synchronous params typing in Next.js 15" \
    "params:\s*\{\s*[a-zA-Z0-9_]+\s*:\s*string" \
    "{page.tsx,layout.tsx,route.ts}" \
    "Next.js 15 requires params to be typed as Promise<{ ... }> and resolved with await params." \
    "HIGH"

# 13. Commented-out dead code
check_pattern "Commented-out dead code" \
    "^\s*//\s*(const|let|var|import|export|function)\s+" \
    "{ts,tsx,js,jsx}" \
    "Purge commented-out dead code. Rely on Git version history rather than cluttering active files." \
    "MEDIUM"

# 14. Meaningless / Obvious comments
check_pattern "Meaningless / Obvious comments (narrating code)" \
    "//\s*(render\s+(component|button|ui)|handle\s+(click|submit)|fetch\s+(data|user)|set\s+state)\b" \
    "{ts,tsx,js,jsx}" \
    "Remove meaningless comments that merely restate what the code already says. Document the 'WHY', not the 'WHAT'." \
    "LOW"

# 15. Unslop: AI buzzwords in code comments
check_pattern "AI buzzwords in code comments (Unslop)" \
    "//.*\b(delve|testament|tapestry|crucial|pivotal|foster|game-changer)\b" \
    "{ts,tsx,js,jsx}" \
    "Apply Unslop: replace AI buzzwords with plain, concrete technical descriptions." \
    "LOW"

# 16. Array index used as React key in .map() (FE-KEY-INDEX)
echo ""
echo "🔍 Checking: Array index used as React key in .map() (FE-KEY-INDEX)"
KEY_INDEX_CANDIDATE_PATTERN='\.map[[:space:]]*\([[:space:]]*\([^)]*,[[:space:]]*[a-zA-Z0-9_]+([[:space:]]*:[[:space:]]*number)?[[:space:]]*\)[[:space:]]*=>[[:space:]]*\(?[[:space:]]*<[a-zA-Z0-9_.]+[^>]*[[:space:]]key=[[:space:]]*\{[[:space:]]*[a-zA-Z0-9_]+[[:space:]]*\}'
KEY_INDEX_RE='\.map[[:space:]]*\([[:space:]]*\([^)]*,[[:space:]]*([a-zA-Z0-9_]+)([[:space:]]*:[[:space:]]*number)?[[:space:]]*\)[[:space:]]*=>[[:space:]]*\(?[[:space:]]*<[a-zA-Z0-9_.]+[^>]*[[:space:]]key=[[:space:]]*\{[[:space:]]*([a-zA-Z0-9_]+)[[:space:]]*\}'
if command -v rg >/dev/null 2>&1; then
    KEY_RAW_MATCHES=$(rg -n --glob "*.tsx" --glob "*.jsx" "$KEY_INDEX_CANDIDATE_PATTERN" "$TARGET_DIR" 2>/dev/null || true)
else
    KEY_RAW_MATCHES=$(grep -rn --include="*.tsx" --include="*.jsx" -E "$KEY_INDEX_CANDIDATE_PATTERN" "$TARGET_DIR" 2>/dev/null || true)
fi
KEY_MATCHES=""
while IFS= read -r line; do
    [ -z "$line" ] && continue
    if [[ "$line" =~ $KEY_INDEX_RE ]] && [ "${BASH_REMATCH[1]}" = "${BASH_REMATCH[3]}" ]; then
        if [ -n "$KEY_MATCHES" ]; then
            KEY_MATCHES="$KEY_MATCHES"$'\n'"$line"
        else
            KEY_MATCHES="$line"
        fi
    fi
done <<< "$KEY_RAW_MATCHES"
if [ -n "$KEY_MATCHES" ]; then
    KEY_COUNT=$(echo "$KEY_MATCHES" | wc -l | tr -d ' ')
    echo "⚠️  Found $KEY_COUNT occurrences (MEDIUM):"
    echo "$KEY_MATCHES" | head -n 5
    if [ "$KEY_COUNT" -gt 5 ]; then
        echo "   ... and $((KEY_COUNT - 5)) more."
    fi
    echo "💡 Advice: Using map array index as React key degrades reconciliation and causes state bugs on list reordering. Use a stable unique ID."
    WARNINGS=$((WARNINGS + 1))
else
    echo "✅ None found."
fi

echo ""
echo "=========================================================="
if [ "$WARNINGS" -eq 0 ]; then
    echo "Success: No critical static performance or code quality anti-patterns detected."
    echo "=========================================================="
    exit 0
else
    echo "Audit complete: Found $WARNINGS potential areas flagged ($CRITICAL_COUNT critical)."
    echo "=========================================================="
    if [ "$STRICT_MODE" = true ] && [ "$CRITICAL_COUNT" -gt 0 ]; then
        echo "Strict mode failure: $CRITICAL_COUNT critical issue(s) detected."
        exit 1
    fi
    exit 0
fi
