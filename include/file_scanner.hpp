#pragma once
#include <string>
#include <vector>
#include <cstdint>
struct FileListResult { std::vector<std::string> files, errors; };
struct ScanOptions { bool recursive{}; std::vector<std::string> extensions{".txt"}; std::string filename; double min_kb{}, max_kb{}; std::vector<std::string> selected_files; };
FileListResult list_files(const std::string& root, const ScanOptions& options = {});
inline FileListResult list_txt_files(const std::string& root) { return list_files(root); }
