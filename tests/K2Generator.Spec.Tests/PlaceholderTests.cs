using K2Generator.Spec;

namespace K2Generator.Spec.Tests;

public class PlaceholderTests
{
    [Fact]
    public void SpecLibraryIsReferenced()
    {
        Assert.Equal("K2Generator.Spec", typeof(SpecAssembly).Assembly.GetName().Name);
    }
}
