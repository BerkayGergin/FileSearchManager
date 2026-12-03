#include "file_scanner.hpp"
#include "parallel_search.hpp"
#include <chrono>
#include <cmath>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <locale>
#include <sstream>
#include <stdexcept>
using Clock=std::chrono::steady_clock;
namespace {
// Replace malformed UTF-8 with U+FFFD, keeping valid UTF-8 and JSON control escapes.
std::string quote(const std::string& s){
    std::ostringstream out;out<<'"';
    for(std::size_t i=0;i<s.size();){unsigned char c=s[i];
        if(c<128){++i;if(c=='"'||c=='\\')out<<'\\'<<static_cast<char>(c);else if(c<32)out<<"\\u00"<<std::hex<<std::setw(2)<<std::setfill('0')<<static_cast<int>(c)<<std::dec;else out<<static_cast<char>(c);continue;}
        std::size_t n=c>=0xC2&&c<=0xDF?2:c>=0xE0&&c<=0xEF?3:c>=0xF0&&c<=0xF4?4:0;
        bool ok=n&&i+n<=s.size();if(ok){for(std::size_t j=1;j<n;++j)if((static_cast<unsigned char>(s[i+j])&0xC0)!=0x80)ok=false;unsigned char b=s[i+1];if((c==0xE0&&b<0xA0)||(c==0xED&&b>=0xA0)||(c==0xF0&&b<0x90)||(c==0xF4&&b>=0x90))ok=false;}
        if(ok){out<<s.substr(i,n);i+=n;}else{out<<"\\ufffd";++i;}
    }out<<'"';return out.str();
}
std::uint64_t digest(const std::vector<Match>& matches){std::uint64_t h=14695981039346656037ULL;auto byte=[&](unsigned char c){h^=c;h*=1099511628211ULL;};auto number=[&](std::uint64_t n){for(int i=0;i<8;++i){byte(static_cast<unsigned char>(n&255));n>>=8;}};auto str=[&](const std::string& s){number(s.size());for(unsigned char c:s)byte(c);};for(const auto& m:matches){str(m.file_path);number(m.line_number);str(m.line_text);}return h;}
std::size_t integer(const std::string& s){if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("Invalid integer: "+s);std::size_t pos=0;auto v=std::stoull(s,&pos);if(pos!=s.size()||v>static_cast<std::size_t>(-1))throw std::runtime_error("Invalid integer: "+s);return static_cast<std::size_t>(v);}
double decimal(const std::string& s){std::size_t p=0;double v=std::stod(s,&p);if(p!=s.size()||!std::isfinite(v)||v<0)throw std::runtime_error("Invalid size: "+s);return v;}
double ms(Clock::time_point a,Clock::time_point b){return std::chrono::duration<double,std::milli>(b-a).count();}
void usage(){std::cout<<"FileSearchManager V3.0.0\nfilesearch DIRECTORY QUERY THREADS [--recursive] [--extensions .txt,.md] [--filename TEXT] [--min-kb N] [--max-kb N] [--file RELATIVE_PATH] [--schedule static|dynamic] [--operator AND|OR|NOT|CONTAINS] [--second-query TEXT] [--ignore-case] [--whole-word] [--json] [--quiet] [--limit N]\n";}
}
int main(int argc,char** argv){std::cout.imbue(std::locale::classic());bool json=false;for(int i=4;i<argc;++i)if(std::string(argv[i])=="--json")json=true;
    try{
        if(argc==2&&std::string(argv[1])=="--help"){usage();return 0;}if(argc==2&&std::string(argv[1])=="--version"){std::cout<<"3.0.0\n";return 0;}if(argc<4)throw std::runtime_error("Expected DIRECTORY QUERY THREADS; see --help");
        std::string root=argv[1];SearchOptions search;search.query=argv[2];auto count=integer(argv[3]);ScanOptions scan;Schedule schedule=Schedule::Static;bool quiet=false;std::size_t limit=static_cast<std::size_t>(-1);
        for(int i=4;i<argc;++i){std::string arg=argv[i];auto val=[&](){if(i+1>=argc)throw std::runtime_error("Missing value for "+arg);return std::string(argv[++i]);};
            if(arg=="--json")json=true;else if(arg=="--quiet")quiet=true;else if(arg=="--recursive")scan.recursive=true;else if(arg=="--ignore-case")search.ignore_case=true;else if(arg=="--whole-word")search.whole_word=true;
            else if(arg=="--filename")scan.filename=val();else if(arg=="--min-kb")scan.min_kb=decimal(val());else if(arg=="--max-kb")scan.max_kb=decimal(val());else if(arg=="--file")scan.selected_files.push_back(val());else if(arg=="--limit")limit=integer(val());else if(arg=="--second-query")search.second_query=val();
            else if(arg=="--extensions"){scan.extensions.clear();std::istringstream parts(val());std::string ext;while(std::getline(parts,ext,',')){if(ext.empty()||ext[0]!='.'||ext.find('/')!=std::string::npos||ext.find('\\')!=std::string::npos)throw std::runtime_error("Invalid extension: "+ext);scan.extensions.push_back(ext);}if(scan.extensions.empty())throw std::runtime_error("Select at least one extension");}
            else if(arg=="--schedule"){auto v=val();if(v=="static")schedule=Schedule::Static;else if(v=="dynamic")schedule=Schedule::Dynamic;else throw std::runtime_error("Invalid scheduling method");}
            else if(arg=="--operator"){auto v=val();if(v=="AND")search.op=SearchOperator::And;else if(v=="OR")search.op=SearchOperator::Or;else if(v=="NOT")search.op=SearchOperator::Not;else if(v=="CONTAINS")search.op=SearchOperator::Contains;else throw std::runtime_error("Invalid search operator");}
            else throw std::runtime_error("Unknown option: "+arg);
        }
        if(count<1||count>8)throw std::runtime_error("Thread count must be 1-8");
        if(!valid_query(search))throw std::runtime_error("Query must not be empty; Boolean mode requires a second query");
        if(scan.max_kb>0&&scan.min_kb>scan.max_kb)throw std::runtime_error("Minimum size exceeds maximum");
        if(!std::filesystem::is_directory(root))throw std::runtime_error("Invalid directory: "+root);
        auto a=Clock::now();auto files=list_files(root,scan);auto b=Clock::now();auto r=parallel_search(files.files,search,count,schedule);auto c=Clock::now();sort_matches(r.matches);auto d=Clock::now();auto hash=digest(r.matches);auto errors=std::move(files.errors);errors.insert(errors.end(),r.errors.begin(),r.errors.end());auto shown=quiet?std::size_t{0}:std::min(limit,r.matches.size());
        std::cout<<std::fixed<<std::setprecision(6);
        if(json){std::cout<<"{\"version\":\"3.0.0\",\"files_discovered\":"<<files.files.size()<<",\"files_scanned\":"<<r.files_scanned<<",\"matching_lines\":"<<r.matches.size()<<",\"match_count\":"<<r.matches.size()<<",\"threads\":"<<count<<",\"thread_count\":"<<count<<",\"scheduling\":"<<quote(schedule==Schedule::Static?"static":"dynamic")<<",\"bytes_read\":"<<r.bytes_read<<",\"scan_ms\":"<<ms(a,b)<<",\"search_ms\":"<<ms(b,c)<<",\"total_ms\":"<<ms(a,d)<<",\"result_digest\":"<<quote(std::to_string(hash))<<",\"returned_matches\":"<<shown<<",\"truncated\":"<<(shown<r.matches.size()?"true":"false")<<",\"matches\":[";
            for(std::size_t i=0;i<shown;++i){if(i)std::cout<<',';auto& m=r.matches[i];std::cout<<"{\"file_path\":"<<quote(m.file_path)<<",\"line_number\":"<<m.line_number<<",\"line_text\":"<<quote(m.line_text)<<'}';}
            std::cout<<"],\"workers\":[";for(std::size_t i=0;i<r.workers.size();++i){if(i)std::cout<<',';auto& w=r.workers[i];std::cout<<"{\"worker_id\":"<<w.worker_id<<",\"files_attempted\":"<<w.files_attempted<<",\"files_scanned\":"<<w.files_scanned<<",\"match_count\":"<<w.match_count<<",\"error_count\":"<<w.error_count<<",\"bytes_read\":"<<w.bytes_read<<",\"elapsed_ms\":"<<w.elapsed_ms<<'}';}
            std::cout<<"],\"errors\":[";for(std::size_t i=0;i<errors.size();++i){if(i)std::cout<<',';std::cout<<quote(errors[i]);}std::cout<<"]}\n";
        }else{for(std::size_t i=0;i<shown;++i){auto& m=r.matches[i];std::cout<<m.file_path<<':'<<m.line_number<<": "<<m.line_text<<'\n';}std::cout<<"Files scanned: "<<r.files_scanned<<"\nMatching lines: "<<r.matches.size()<<"\nThreads: "<<count<<" ("<<(schedule==Schedule::Static?"static":"dynamic")<<")\nScan: "<<ms(a,b)<<" ms\nSearch: "<<ms(b,c)<<" ms\nTotal: "<<ms(a,d)<<" ms\n";for(auto& e:errors)std::cerr<<e<<'\n';}
        return errors.empty()?0:2;
    }catch(const std::exception& e){if(json)std::cout<<"{\"errors\":["<<quote(e.what())<<"]}\n";else std::cerr<<"Error: "<<e.what()<<'\n';return 1;}
}
