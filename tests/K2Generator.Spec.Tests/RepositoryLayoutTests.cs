namespace K2Generator.Spec.Tests;

public class RepositoryLayoutTests
{
    // Walks up from the test output folder to the folder that holds PLAN.md.
    private static string RepositoryRoot()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null && !File.Exists(Path.Combine(dir.FullName, "PLAN.md")))
        {
            dir = dir.Parent;
        }
        Assert.NotNull(dir);
        return dir!.FullName;
    }

    [Fact]
    public void RootHoldsExactlyOneSolutionSoPlainDotnetTestWorks()
    {
        var root = RepositoryRoot();
        var buildFiles = Directory.GetFiles(root, "*.sln")
            .Concat(Directory.GetFiles(root, "*.slnx"))
            .Concat(Directory.GetFiles(root, "*.csproj"))
            .ToArray();

        var solution = Assert.Single(buildFiles);
        var text = File.ReadAllText(solution).Replace('\\', '/');
        Assert.Contains("compiler/K2Generator.Spec/K2Generator.Spec.csproj", text);
        Assert.Contains("tests/K2Generator.Spec.Tests/K2Generator.Spec.Tests.csproj", text);
    }
}
