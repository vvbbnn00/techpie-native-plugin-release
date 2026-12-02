Pod::Spec.new do |s|
  s.name = 'techpie_native_plugin'
  s.version = '0.1.0'
  s.summary = 'Native platform support for the TechPie app.'
  s.homepage = 'https://github.com/vvbbnn00/techpie-native-plugin-release'
  s.author = 'TechPie'
  s.license = { :type => 'Proprietary' }
  s.source = { :path => '.' }
  s.platform = :osx, '12.0'
  s.vendored_frameworks = 'Frameworks/TechPieEcardAuth.framework'
  s.dependency 'FlutterMacOS'
end
