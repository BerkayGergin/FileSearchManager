#pragma once
#include <string>
#include <vector>
#include <cstddef>
#include <cstdint>
struct Match { std::string file_path; std::size_t line_number{}; std::string line_text; };
struct WorkerStats { std::size_t worker_id{}, files_attempted{}, files_scanned{}, match_count{}, error_count{}; std::uintmax_t bytes_read{}; double elapsed_ms{}; };
struct SearchResult { std::vector<Match> matches; std::vector<std::string> errors; std::size_t files_scanned{}; std::uintmax_t bytes_read{}; std::vector<WorkerStats> workers; };
enum class SearchOperator { Contains, And, Or, Not };
struct SearchOptions { std::string query; SearchOperator op{SearchOperator::Contains}; std::string second_query; bool ignore_case{}, whole_word{}; };
bool valid_query(const SearchOptions& options);
bool matches_line(const std::string& line, const SearchOptions& options);
SearchResult search_file(const std::string& path, const SearchOptions& options);
inline SearchResult search_file(const std::string& path, const std::string& query) { return search_file(path, SearchOptions{query, SearchOperator::Contains, "", false, false}); }
