#include "file_scanner.hpp"
#include <filesystem>
#include <algorithm>
#include <set>
namespace fs=std::filesystem;
FileListResult list_files(const std::string& root,const ScanOptions& o){
    FileListResult r;std::error_code ec;fs::path base(root);
    if(!fs::is_directory(base,ec)){r.errors.push_back("Invalid directory: "+root);return r;}
    std::set<std::string> selected;
    for(const auto& s:o.selected_files){fs::path p(s);auto norm=p.lexically_normal(); if(p.is_absolute() || norm.empty() || *norm.begin()==".."){r.errors.push_back("Invalid relative file: "+s);continue;} selected.insert(norm.generic_string());}
    auto process=[&](const fs::directory_entry& e){
        std::error_code err;auto status=e.symlink_status(err);if(err){r.errors.push_back("Cannot inspect: "+e.path().string());return;}
        if(!fs::is_regular_file(status))return;
        auto p=e.path();auto rel=p.lexically_relative(base).generic_string();
        if(!o.selected_files.empty() && !selected.count(rel))return;
        if(std::find(o.extensions.begin(),o.extensions.end(),p.extension().string())==o.extensions.end())return;
        if(!o.filename.empty() && p.filename().string().find(o.filename)==std::string::npos)return;
        auto bytes=e.file_size(err);if(err){r.errors.push_back("Cannot get size: "+p.string());return;}
        double kb=static_cast<double>(bytes)/1024.0;if(kb<o.min_kb || (o.max_kb>0 && kb>o.max_kb))return;
        r.files.push_back(p.generic_string());
    };
    auto traverse=[&](auto it,auto end){while(it!=end){process(*it);it.increment(ec);if(ec){r.errors.push_back("Directory traversal: "+ec.message());break;}}};
    if(o.recursive){fs::recursive_directory_iterator it(base,fs::directory_options::none,ec);if(!ec)traverse(it,fs::recursive_directory_iterator{});}
    else{fs::directory_iterator it(base,fs::directory_options::none,ec);if(!ec)traverse(it,fs::directory_iterator{});}
    if(ec && r.errors.empty())r.errors.push_back("Directory traversal: "+ec.message());
    std::sort(r.files.begin(),r.files.end());return r;
}
