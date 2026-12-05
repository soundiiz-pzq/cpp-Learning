#include <iostream>
#include <vector>
#include <string>
int main() {
    std::vector<std::string> v{"MSVC", "x64", "OK"};
    for (const auto& s : v) std::cout << s << " ";
    std::cout << "| _MSC_VER=" << _MSC_VER << std::endl;
    return 0;
}