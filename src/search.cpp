#include "search.hpp"
#include <fstream>
#include <utility>
namespace {
char lower_ascii(char c) { return c >= 'A' && c <= 'Z' ? static_cast<char>(c + ('a'-'A')) : c; }
std::string fold(std::string s) { for (auto& c : s) c = lower_ascii(c); return s; }
bool word(unsigned char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_' || c >= 128; }
bool contains(const std::string& line, const std::string& q, bool whole) {
    if (q.empty()) return false;
    for (std::size_t pos = line.find(q); pos != std::string::npos; pos = line.find(q, pos+1)) {
        if (!whole || ((pos == 0 || !word(static_cast<unsigned char>(line[pos-1]))) && (pos+q.size() == line.size() || !word(static_cast<unsigned char>(line[pos+q.size()]))))) return true;
    }
    return false;
}
bool nonblank(const std::string& s) { return s.find_first_not_of(" \t\r\n") != std::string::npos; }
struct Matcher {
    SearchOptions o;
    explicit Matcher(SearchOptions in):o(std::move(in)) { if(o.ignore_case){o.query=fold(o.query);o.second_query=fold(o.second_query);} }
    bool operator()(const std::string& original) const {
        const std::string normalized = o.ignore_case ? fold(original) : std::string{};
        const auto& line = o.ignore_case ? normalized : original;
        bool a=contains(line,o.query,o.whole_word);
        switch(o.op) { case SearchOperator::Contains:return a; case SearchOperator::And:return a && contains(line,o.second_query,o.whole_word); case SearchOperator::Or:return a || contains(line,o.second_query,o.whole_word); case SearchOperator::Not:return a && !contains(line,o.second_query,o.whole_word); }
        return false;
    }
};
}
bool valid_query(const SearchOptions& o) { return nonblank(o.query) && (o.op==SearchOperator::Contains || nonblank(o.second_query)); }
bool matches_line(const std::string& line,const SearchOptions& o){ return valid_query(o) && Matcher(o)(line); }
SearchResult search_file(const std::string& path,const SearchOptions& o){
    SearchResult r;
    if(!valid_query(o)){r.errors.push_back("Invalid search query");return r;}
    std::ifstream input(path,std::ios::binary);
    if(!input){r.errors.push_back("Cannot open: "+path);return r;}
    Matcher matcher(o);std::string line;std::size_t n=0;
    while(std::getline(input,line)){
        ++n; r.bytes_read+=line.size()+(!input.eof()?1:0);
        if(!line.empty() && line.back()=='\r') line.pop_back();
        if(matcher(line)) r.matches.push_back({path,n,line});
    }
    if(input.bad() || !input.eof()){r.matches.clear();r.errors.push_back("Read failed: "+path);return r;}
    r.files_scanned=1;return r;
}
