using MER.Features;
using UnityEngine;
using Xunit;

namespace ProjectMER.Tests;

public class VectorConverterTests
{
	private sealed class VectorHolder
	{
		public Vector3 Position { get; set; }
	}

	[Fact]
	public void VectorConverter_AcceptsOnlyVector3()
	{
		VectorConverter converter = new();
		Assert.True(converter.Accepts(typeof(Vector3)));
		Assert.False(converter.Accepts(typeof(Vector2)));
		Assert.False(converter.Accepts(typeof(string)));
	}

	[Fact]
	public void YamlParser_RoundTripsVector3()
	{
		VectorHolder input = new() { Position = new Vector3(1.25f, -3.5f, 42.0f) };

		string yaml = YamlParser.Serializer.Serialize(input);
		VectorHolder output = YamlParser.Deserializer.Deserialize<VectorHolder>(yaml);

		Assert.Equal(input.Position.x, output.Position.x, 3);
		Assert.Equal(input.Position.y, output.Position.y, 3);
		Assert.Equal(input.Position.z, output.Position.z, 3);
	}
}
