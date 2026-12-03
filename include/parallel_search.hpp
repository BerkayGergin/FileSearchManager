#pragma once
#include "search.hpp"
enum class Schedule { Static, Dynamic };
// fail_after is a test-only injection seam, not exposed through the CLI.
SearchResult parallel_search(const std::vector<std::string>& files, const SearchOptions& options, std::size_t thread_count, Schedule schedule = Schedule::Static, std::size_t fail_after = static_cast<std::size_t>(-1));
inline SearchResult parallel_search(const std::vector<std::string>& files, const std::string& query, std::size_t thread_count) { return parallel_search(files, SearchOptions{query, SearchOperator::Contains, "", false, false}, thread_count); }
void sort_matches(std::vector<Match>& matches);
